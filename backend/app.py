"""
Contract Gap Analyzer — Flask API Backend
Configuration-driven forensic procurement risk engine.
"""
import json
import logging
import os
import re
import threading
import time
from datetime import datetime, timezone
from typing import Optional

from dotenv import load_dotenv

# Load .env from the backend directory before anything else reads env vars
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

import anthropic
import docx
from flask import Flask, jsonify, request
from flask_cors import CORS
from pdfminer.high_level import extract_text as pdf_extract_text
from pydantic import create_model

# ─────────────────────────────────────────────
# Config loader (re-read on every call so
# updating risk_config.json is instantly live)
# ─────────────────────────────────────────────
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "risk_config.json")


def load_config() -> dict:
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)


# ─────────────────────────────────────────────
# File-format router — .docx / .pdf / plain text
# ─────────────────────────────────────────────
def extract_text_from_file(file_storage) -> str:
    """
    Accepts a Werkzeug FileStorage object and returns plain text regardless
    of whether the uploaded file is a Word document, PDF, or plain text.
    """
    filename = (file_storage.filename or "").lower()

    if filename.endswith(".docx"):
        import io
        raw = file_storage.read()
        document = docx.Document(io.BytesIO(raw))
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        # Also pull text from tables
        for table in document.tables:
            for row in table.rows:
                row_text = "  |  ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    paragraphs.append(row_text)
        return "\n".join(paragraphs)

    if filename.endswith(".pdf"):
        import io
        raw = file_storage.read()
        return pdf_extract_text(io.BytesIO(raw)) or ""

    # Plain text fallback (.txt, .csv, no extension, anything else)
    return file_storage.read().decode("utf-8", errors="replace")


# ─────────────────────────────────────────────
# Thread-safe log buffer  (served by /api/logs)
# ─────────────────────────────────────────────
_log_lock = threading.Lock()
_log_buffer: list[dict] = []

LOG_LEVELS = {"INFO": "INFO", "WARN": "WARN", "ERROR": "ERROR", "DEBUG": "DEBUG"}


def push_log(message: str, level: str = "INFO") -> None:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "message": message,
    }
    with _log_lock:
        _log_buffer.append(entry)
        if len(_log_buffer) > 1000:  # cap memory
            _log_buffer.pop(0)
    # mirror to Python logger so VS Code debug console also shows them
    getattr(logging, level.lower(), logging.info)(message)


# ─────────────────────────────────────────────
# Dynamic Pydantic schema from risk_config.json
# pydantic.create_model() is the key runtime call
# ─────────────────────────────────────────────
def build_extraction_schema(config: dict) -> type:
    """
    Builds a Pydantic model at runtime from risk_config parameters.
    Adding/removing a parameter in risk_config.json automatically
    changes the LLM extraction contract — zero code changes required.
    """
    fields: dict = {}
    for param in config["parameters"]:
        fields[param["key"]] = (Optional[float], None)
    fields["confidence"] = (Optional[float], None)  # 0-1 extraction confidence
    fields["notes"] = (Optional[str], None)  # free-text caveats from LLM
    return create_model("ContractMetrics", **fields)


# ─────────────────────────────────────────────
# Keyword-density document classifier
# ─────────────────────────────────────────────
def classify_document(text: str, config: dict) -> str:
    clf = config["classifier"]
    text_lower = text.lower()
    total_words = max(len(text_lower.split()), 1)

    sla_hits = sum(text_lower.count(kw) for kw in clf["sla_keywords"])
    commodity_hits = sum(text_lower.count(kw) for kw in clf["commodity_keywords"])

    sla_density = sla_hits / total_words
    commodity_density = commodity_hits / total_words

    push_log(
        f"Classifier → SLA density={sla_density:.5f}  "
        f"Commodity density={commodity_density:.5f}"
    )

    sla_thr = clf["sla_density_threshold"]
    com_thr = clf["commodity_density_threshold"]
    hyb_thr = clf["hybrid_threshold"]

    if sla_density >= sla_thr and commodity_density >= hyb_thr:
        doc_type = "Hybrid"
    elif sla_density >= sla_thr:
        doc_type = "SLA-Focused"
    elif commodity_density >= com_thr:
        doc_type = "Commodity-Based"
    else:
        doc_type = "General / Unclassified"

    push_log(f"Document classified as: [{doc_type}]")
    return doc_type


# ─────────────────────────────────────────────
# Weighted risk score calculator
# ─────────────────────────────────────────────
def calculate_risk_score(metrics: dict, config: dict) -> float:
    """
    Maps each metric onto [0, 1] using its warn/critical thresholds,
    multiplies by weight, sums to a 0-100 score.
    """
    score = 0.0
    push_log("Calculating weighted risk score...")
    for param in config["parameters"]:
        key = param["key"]
        value = metrics.get(key)
        if value is None:
            push_log(f"  {key}: MISSING — skipped", "WARN")
            continue
        warn = param["threshold_warn"]
        critical = param["threshold_critical"]
        weight = param["weight"]

        if value >= critical:
            normalized = 1.0
        elif value >= warn:
            normalized = 0.5 + 0.5 * (value - warn) / max(critical - warn, 1e-9)
        else:
            normalized = 0.5 * value / max(warn, 1e-9)

        contribution = weight * normalized * 100
        push_log(
            f"  {key}: value={value}  normalized={normalized:.3f}  "
            f"weight={weight}  contribution={contribution:.2f}pts"
        )
        score += weight * normalized

    final = round(min(score * 100, 100.0), 2)
    push_log(f"Final weighted risk score: {final}/100")
    return final


# ─────────────────────────────────────────────
# LLM extraction via Anthropic SDK
# ─────────────────────────────────────────────
def extract_metrics_llm(
    text: str, doc_type: str, config: dict, vendor_name: str
) -> dict:
    push_log(f"LLM extraction starting — model={config['llm']['model']}")

    ExtractionModel = build_extraction_schema(config)
    schema = ExtractionModel.model_json_schema()

    param_instructions = "\n".join(
        f"  - {p['key']} ({p['unit']}): {p['llm_instruction']}"
        for p in config["parameters"]
    )

    prompt = (
        f"Document Type: {doc_type}\n"
        f"Vendor: {vendor_name}\n\n"
        f"--- DOCUMENT TEXT (truncated to 8000 chars) ---\n"
        f"{text[:8000]}\n"
        f"--- END DOCUMENT ---\n\n"
        f"Extract these metrics:\n{param_instructions}\n\n"
        f"Return a JSON object matching this exact schema:\n"
        f"{json.dumps(schema, indent=2)}\n\n"
        f"Return ONLY the JSON object. If a metric is absent, set it to null."
    )

    llm_cfg = config["llm"]
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

    _zero_usage = {"input_tokens": 0, "output_tokens": 0}

    try:
        response = client.messages.create(
            model=llm_cfg["model"],
            max_tokens=llm_cfg["max_tokens"],
            temperature=llm_cfg["temperature"],
            system=llm_cfg["system_prompt"],
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text
        usage = {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        push_log(
            f"LLM extraction complete — "
            f"in={usage['input_tokens']:,} out={usage['output_tokens']:,} tokens"
        )

        json_match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not json_match:
            push_log("Could not parse JSON from LLM response", "WARN")
            return {}, usage
        extracted = json.loads(json_match.group())
        validated = ExtractionModel(**extracted)
        result = validated.model_dump()
        push_log(
            f"Extraction validated — "
            f"{sum(1 for v in result.values() if v is not None)} fields populated"
        )
        return result, usage

    except anthropic.APIError as e:
        push_log(f"Anthropic API error: {e}", "ERROR")
        return {}, _zero_usage
    except json.JSONDecodeError as e:
        push_log(f"JSON parse error in LLM output: {e}", "ERROR")
        return {}, _zero_usage


# ─────────────────────────────────────────────
# Battlecard generator
# ─────────────────────────────────────────────
def generate_battlecard_llm(
    vendor_name: str,
    risk_score: float,
    severity: str,
    metrics: dict,
    doc_type: str,
    config: dict,
) -> str:
    push_log(f"Generating negotiation battlecard via LLM...")
    rem_cfg = config["remediation"]
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

    # Label metrics with human-readable names for the prompt
    param_map = {p["key"]: p["label"] for p in config["parameters"]}
    metrics_str = "\n".join(
        f"  {param_map.get(k, k)}: {v}"
        for k, v in metrics.items()
        if v is not None and k not in ("confidence", "notes")
    )

    prompt = rem_cfg["prompt_template"].format(
        vendor=vendor_name,
        risk_score=risk_score,
        severity=severity,
        doc_type=doc_type,
        metrics=metrics_str,
    )

    _zero_usage = {"input_tokens": 0, "output_tokens": 0}

    try:
        response = client.messages.create(
            model=rem_cfg["model"],
            max_tokens=rem_cfg["max_tokens"],
            temperature=rem_cfg["temperature"],
            messages=[{"role": "user", "content": prompt}],
        )
        battlecard = response.content[0].text.strip()
        usage = {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        push_log(
            f"Battlecard generated — "
            f"in={usage['input_tokens']:,} out={usage['output_tokens']:,} tokens"
        )
        return battlecard, usage
    except anthropic.APIError as e:
        push_log(f"Battlecard LLM error: {e} — using rule-based fallback", "WARN")
        return _rule_based_battlecard(vendor_name, risk_score, metrics, config), _zero_usage


def _rule_based_battlecard(
    vendor_name: str, risk_score: float, metrics: dict, config: dict
) -> str:
    """Deterministic fallback when ANTHROPIC_API_KEY is absent or API errors."""
    bullets = []
    param_map = {p["key"]: p for p in config["parameters"]}

    pv = metrics.get("price_variance_pct") or 0
    p = param_map.get("price_variance_pct", {})
    if pv >= (p.get("threshold_critical", 200)):
        bullets.append(
            f"- **Immediate Price Cap Clause**: Demand a 36-month price lock capping "
            f"annual increases at CPI+3%. The current {pv:.0f}% price variance exceeds "
            f"the {p.get('threshold_critical', 200):.0f}% critical threshold — escalate "
            f"to CFO review and pause PO approval pending written justification."
        )
    elif pv >= (p.get("threshold_warn", 50)):
        bullets.append(
            f"- **Competitive Benchmarking RFQ**: The {pv:.0f}% price variance triggers "
            f"a mandatory market comparison. Issue an RFQ to 3 alternate vendors within "
            f"10 business days and use results to negotiate a Most-Favoured-Customer clause."
        )
    else:
        bullets.append(
            f"- **Price Monitoring Clause**: Insert a 12-month pricing transparency "
            f"obligation requiring {vendor_name} to disclose rate card changes 90 days "
            f"in advance with documented cost justification."
        )

    sla = metrics.get("sla_breach_risk") or 0
    p2 = param_map.get("sla_breach_risk", {})
    if sla >= (p2.get("threshold_critical", 0.75)):
        bullets.append(
            f"- **SLA Penalty & Termination Rights**: Negotiate tiered service credits "
            f"(10% → 30% monthly fee) for uptime breaches. Insert auto-termination rights "
            f"if SLA is breached for 3+ consecutive months. Current breach risk score: "
            f"{sla:.0%} exceeds the critical {p2.get('threshold_critical', 0.75):.0%} threshold."
        )
    else:
        bullets.append(
            f"- **Governance & Audit Structure**: Add quarterly SLA compliance reporting "
            f"with third-party audit rights exercisable by the buyer. Establish a joint "
            f"steering committee with 30-day breach escalation and written remediation plans."
        )

    cd = metrics.get("consumption_delta_pct") or 0
    ls = metrics.get("licensing_shift_risk") or 0
    p3 = param_map.get("consumption_delta_pct", {})
    if cd >= (p3.get("threshold_critical", 500)) or ls > 0.7:
        bullets.append(
            f"- **Consumption Audit & Substitution Rights**: The {cd:.0f}% consumption "
            f"surge and {ls:.0%} licensing shift risk mandate quarterly consumption "
            f"reconciliation with 60-day volume-tier repricing windows. Evaluate product "
            f"substitution alternatives and secure an exit clause for model changes with "
            f"180-day transition support at no additional cost."
        )
    else:
        bullets.append(
            f"- **Volume Tier Renegotiation**: Use the {cd:.0f}% consumption growth as "
            f"leverage to negotiate improved volume-tiered pricing, minimum purchase "
            f"discounts, or a multi-year commitment incentive in the next renewal cycle."
        )

    return "\n\n".join(bullets)


# ─────────────────────────────────────────────
# Audit trail persistence
# ─────────────────────────────────────────────
def append_audit_trail(record: dict) -> None:
    logs_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(logs_dir, exist_ok=True)
    trail_path = os.path.join(logs_dir, "audit_trail.jsonl")
    with open(trail_path, "a") as f:
        f.write(json.dumps(record) + "\n")


# ─────────────────────────────────────────────
# Flask application
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)

app = Flask(__name__)
CORS(
    app,
    resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174"]}},
)


@app.route("/api/vendors", methods=["GET"])
def get_vendors():
    """Return the list of selectable vendors from risk_config.json."""
    config = load_config()
    vendors = [
        {"id": v["id"], "name": v["name"], "category": v["category"]}
        for v in config["vendor_profiles"]["profiles"]
    ]
    return jsonify(vendors)


@app.route("/api/config", methods=["GET"])
def get_config():
    """Return public config data (parameters + classifier) for the frontend."""
    config = load_config()
    return jsonify(
        {
            "parameters": config["parameters"],
            "classifier": config["classifier"],
        }
    )


@app.route("/api/logs", methods=["GET"])
def get_logs():
    """
    Polling endpoint for the SystemConsole.
    Accepts ?since=<index> so the client only fetches new entries.
    Never blocks — returns immediately with whatever is buffered.
    """
    since = request.args.get("since", 0, type=int)
    with _log_lock:
        new_logs = _log_buffer[since:]
        total = len(_log_buffer)
    return jsonify({"logs": new_logs, "total": total})


@app.route("/api/audit", methods=["POST"])
def run_audit():
    """
    Main audit endpoint.
    Accepts multipart/form-data:
      - vendor_id (string)
      - contract (file, optional)
      - po       (file, optional)
      - ola      (file, optional)
    """
    config = load_config()  # live reload every request
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    start_time = time.time()
    total_input_tokens = 0
    total_output_tokens = 0

    push_log("=" * 52)
    push_log(f"AUDIT RUN {run_id}")
    push_log("=" * 52)

    vendor_id = request.form.get("vendor_id", "").strip()
    if not vendor_id:
        return jsonify({"error": "vendor_id is required"}), 400

    vendor = next(
        (v for v in config["vendor_profiles"]["profiles"] if v["id"] == vendor_id),
        None,
    )
    if not vendor:
        return jsonify({"error": f"Unknown vendor_id: {vendor_id}"}), 404

    vendor_name = vendor["name"]
    push_log(f"Vendor  : {vendor_name}")
    push_log(f"Category: {vendor['category']}")

    # Collect uploaded documents — supports .docx, .pdf, and plain text
    doc_texts: dict[str, str] = {}
    for file_key in ("contract", "po", "ola"):
        f = request.files.get(file_key)
        if f and f.filename:
            try:
                content = extract_text_from_file(f)
                ext = os.path.splitext(f.filename)[1].lower() or ".txt"
                doc_texts[file_key] = content
                push_log(
                    f"Loaded {file_key.upper()} [{ext}]: '{f.filename}'  ({len(content):,} chars)"
                )
            except Exception as e:
                push_log(f"Failed to parse {file_key} '{f.filename}': {e}", "ERROR")

    combined_text = "\n\n".join(
        f"[{k.upper()}]\n{v}" for k, v in doc_texts.items()
    )

    # ── Classification ──────────────────────────────────────
    if combined_text.strip():
        doc_type = classify_document(combined_text, config)
        data_source = "uploaded_documents"
    else:
        push_log("No documents uploaded — using vendor mock profile baseline", "WARN")
        doc_type = "Mock/Fallback"
        data_source = "mock_profile"

    # ── Metric Extraction ───────────────────────────────────
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if combined_text.strip() and api_key:
        push_log("Mode: LLM extraction (ANTHROPIC_API_KEY present)")
        metrics, extract_usage = extract_metrics_llm(combined_text, doc_type, config, vendor_name)
        total_input_tokens += extract_usage["input_tokens"]
        total_output_tokens += extract_usage["output_tokens"]
    else:
        if not api_key:
            push_log("Mode: Mock (ANTHROPIC_API_KEY not set — set it to enable LLM)", "WARN")
        else:
            push_log("Mode: Mock (no documents supplied)")
        metrics = {p["key"]: None for p in config["parameters"]}
        data_source = "mock_profile"

    # Fill any nulls from vendor baseline profile
    push_log("Infilling missing metrics from vendor baseline profile...")
    for param in config["parameters"]:
        key = param["key"]
        if metrics.get(key) is None:
            baseline_value = vendor["baseline_metrics"].get(key)
            metrics[key] = baseline_value
            push_log(f"  {key} → {baseline_value} (from baseline)")

    # ── Risk Scoring ────────────────────────────────────────
    risk_score = calculate_risk_score(metrics, config)

    if risk_score >= 75:
        severity = "CRITICAL"
    elif risk_score >= 50:
        severity = "HIGH"
    elif risk_score >= 25:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    push_log(f"Severity: {severity}  |  Risk Score: {risk_score}/100")

    # ── Battlecard Generation ───────────────────────────────
    if api_key:
        battlecard, bc_usage = generate_battlecard_llm(
            vendor_name, risk_score, severity, metrics, doc_type, config
        )
        total_input_tokens += bc_usage["input_tokens"]
        total_output_tokens += bc_usage["output_tokens"]
    else:
        push_log("Generating rule-based battlecard (no API key)")
        battlecard = _rule_based_battlecard(vendor_name, risk_score, metrics, config)

    # ── Build Response ──────────────────────────────────────
    elapsed = round(time.time() - start_time, 2)
    llm_cost = round(
        (total_input_tokens / 1_000_000 * 3.00)
        + (total_output_tokens / 1_000_000 * 15.00),
        6,
    )
    push_log(
        f"Processing complete — {elapsed}s  |  "
        f"tokens: {total_input_tokens + total_output_tokens:,}  |  "
        f"cost: ${llm_cost:.4f}"
    )

    result = {
        "run_id": run_id,
        "vendor_id": vendor_id,
        "vendor_name": vendor_name,
        "vendor_category": vendor["category"],
        "doc_type": doc_type,
        "data_source": data_source,
        "metrics": metrics,
        "risk_score": risk_score,
        "severity": severity,
        "battlecard": battlecard,
        "parameters": config["parameters"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "processing_time_seconds": elapsed,
        "llm_cost_usd": llm_cost,
        "token_usage": {
            "input_tokens": total_input_tokens,
            "output_tokens": total_output_tokens,
            "total_tokens": total_input_tokens + total_output_tokens,
        },
    }

    # ── Persist to audit trail ──────────────────────────────
    with _log_lock:
        log_snapshot = _log_buffer[-30:]
    append_audit_trail({**result, "log_snapshot": log_snapshot})
    push_log(f"Audit trail appended → logs/audit_trail.jsonl")
    push_log("=" * 52)
    push_log(f"AUDIT COMPLETE — {severity} ({risk_score}/100)")
    push_log("=" * 52)

    return jsonify(result)


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    logs_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(logs_dir, exist_ok=True)
    push_log("Contract Gap Analyzer API — starting up")
    cfg = load_config()
    push_log(f"Loaded {len(cfg['parameters'])} risk parameters from risk_config.json")
    push_log(f"Vendor profiles available: {len(cfg['vendor_profiles']['profiles'])}")
    push_log(
        f"ANTHROPIC_API_KEY: {'SET' if os.environ.get('ANTHROPIC_API_KEY') else 'NOT SET — mock mode active'}"
    )
    app.run(debug=True, port=5001, threaded=True, use_reloader=True)
