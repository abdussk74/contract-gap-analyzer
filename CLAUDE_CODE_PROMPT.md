# Claude Code Setup Prompt — Contract Gap Analyzer

Copy everything below this line and paste it into Claude Code on your work computer.

---

Build a web application called **Contract Gap Analyzer** from scratch. This is a forensic procurement tool that detects toxic pricing anomalies during ERP migrations. It uses a React 19 frontend and a Flask Python backend. Claude AI (claude-sonnet-4-6) extracts risk metrics from uploaded contract documents and generates negotiation battlecards.

Create the full project at `./contract-gap-analyzer/` with this exact structure:

```
contract-gap-analyzer/
├── backend/
│   ├── app.py
│   ├── risk_config.json
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── src/
│       ├── main.jsx
│       ├── index.css
│       ├── App.jsx
│       └── components/
│           ├── AuditControlPanel.jsx
│           ├── SystemConsole.jsx
│           ├── KpiRibbon.jsx
│           ├── NegotiationBattlecard.jsx
│           └── ProcessingStats.jsx
└── mock-data/
    ├── alpha/
    │   ├── contract.txt
    │   ├── po.txt
    │   └── ola.txt
    ├── beta/
    │   ├── contract.txt
    │   ├── po.txt
    │   └── ola.txt
    ├── gamma/
    │   ├── contract.txt
    │   ├── po.txt
    │   └── ola.txt
    └── delta/
        ├── contract.txt
        ├── po.txt
        └── ola.txt
```

Create every file with the exact content below. Do not summarise or skip any file.

---

## backend/requirements.txt

```
flask>=3.1.0
flask-cors>=5.0.0
anthropic>=0.40.0
pydantic>=2.7.0
python-dotenv>=1.0.0
python-docx>=1.1.0
pdfminer.six>=20221105
```

---

## backend/.env

```
ANTHROPIC_API_KEY=your-api-key-here
```

Replace `your-api-key-here` with your actual Anthropic API key from https://console.anthropic.com

---

## backend/risk_config.json

```json
{
  "parameters": [
    {
      "key": "price_variance_pct",
      "label": "Price Variance %",
      "weight": 0.40,
      "threshold_warn": 50,
      "threshold_critical": 200,
      "unit": "%",
      "format": "percent",
      "llm_instruction": "Extract the percentage change in unit pricing between the original contract baseline and the current Purchase Order. Look for 'unit price', 'rate card', 'cost per unit', 'price per seat'. Calculate ((new_price - old_price) / old_price) * 100. Return a positive number for increases."
    },
    {
      "key": "consumption_delta_pct",
      "label": "Consumption Delta %",
      "weight": 0.25,
      "threshold_warn": 100,
      "threshold_critical": 500,
      "unit": "%",
      "format": "percent",
      "llm_instruction": "Extract the percentage change in total consumption, volume, or units ordered between the baseline contract and the current PO. Look for 'total quantity', 'volume', 'units consumed', 'API calls', 'GB used', 'hours billed'. Calculate ((new_volume - old_volume) / old_volume) * 100."
    },
    {
      "key": "sla_breach_risk",
      "label": "SLA Breach Risk",
      "weight": 0.20,
      "threshold_warn": 0.40,
      "threshold_critical": 0.75,
      "unit": "score",
      "format": "score",
      "llm_instruction": "Assess the risk of SLA breach on a 0.0 to 1.0 scale. Analyze uptime commitments (below 99.9% raises risk), latency targets, remediation/escalation clauses, penalty structure clarity, and historical incident data in the OLA. 0.0 = no risk, 1.0 = near-certain breach."
    },
    {
      "key": "licensing_shift_risk",
      "label": "Licensing Shift Risk",
      "weight": 0.15,
      "threshold_warn": 0.30,
      "threshold_critical": 0.70,
      "unit": "score",
      "format": "score",
      "llm_instruction": "Detect toxic licensing model shifts on a 0.0 to 1.0 scale. Identify: perpetual-to-subscription migration, seat-based to consumption-based shifts, per-user to enterprise-wide, or any change that increases cost unpredictability. 0.0 = no shift detected, 1.0 = major toxic shift confirmed."
    }
  ],
  "classifier": {
    "sla_keywords": [
      "uptime", "latency", "remediation", "availability", "incident",
      "response time", "rto", "rpo", "penalty", "credit", "service level",
      "escalation", "outage", "downtime", "mttr", "mtbf", "throughput",
      "bandwidth", "resolution time", "breach", "ola", "service window"
    ],
    "commodity_keywords": [
      "unit price", "volume", "sku", "invoice", "quantity", "delivery",
      "purchase order", "line item", "discount", "freight", "rate card",
      "list price", "per unit", "bulk", "net 30", "net 60", "incoterm",
      "catalog", "part number", "shipment", "procurement", "quote"
    ],
    "sla_density_threshold": 0.025,
    "commodity_density_threshold": 0.020,
    "hybrid_threshold": 0.015
  },
  "llm": {
    "model": "claude-sonnet-4-6",
    "temperature": 0.1,
    "max_tokens": 2048,
    "system_prompt": "You are a forensic procurement analyst AI specializing in ERP migration risk assessment. Extract precise numerical metrics and risk scores from contract, purchase order, and OLA documents. Return ONLY valid JSON exactly matching the schema provided. Be conservative — if a metric cannot be reliably determined from the document text, return null for that field. Never fabricate data."
  },
  "remediation": {
    "model": "claude-sonnet-4-6",
    "temperature": 0.3,
    "max_tokens": 1024,
    "prompt_template": "You are a senior contract negotiator protecting enterprise procurement from toxic licensing shifts during an ERP migration.\n\nProcurement Risk Analysis:\n- Vendor: {vendor}\n- Risk Score: {risk_score}/100\n- Severity: {severity}\n- Document Type: {doc_type}\n- Extracted Metrics:\n{metrics}\n\nGenerate EXACTLY 3 actionable remediation bullets in markdown format (each starting with '- **Action Title**:'). Each bullet must be:\n1. Immediately actionable by a procurement team\n2. Specific to the metrics shown (cite actual numbers)\n3. Focused on ONE of: price caps, SLA penalty clauses, audit rights, or product substitution\n\nNo preamble. No summary. Just the 3 bullets."
  },
  "vendor_profiles": {
    "fallback_mode": "mock",
    "profiles": [
      {
        "id": "vendor_alpha",
        "name": "Alpha Systems Ltd",
        "category": "Software & Licensing",
        "baseline_metrics": {
          "price_variance_pct": 215,
          "consumption_delta_pct": 340,
          "sla_breach_risk": 0.72,
          "licensing_shift_risk": 0.85
        }
      },
      {
        "id": "vendor_beta",
        "name": "Beta Infrastructure Co",
        "category": "Cloud & Compute",
        "baseline_metrics": {
          "price_variance_pct": 45,
          "consumption_delta_pct": 520,
          "sla_breach_risk": 0.35,
          "licensing_shift_risk": 0.20
        }
      },
      {
        "id": "vendor_gamma",
        "name": "Gamma Consulting Group",
        "category": "Professional Services",
        "baseline_metrics": {
          "price_variance_pct": 78,
          "consumption_delta_pct": 92,
          "sla_breach_risk": 0.55,
          "licensing_shift_risk": 0.40
        }
      },
      {
        "id": "vendor_delta",
        "name": "Delta Hardware Inc",
        "category": "Hardware & Components",
        "baseline_metrics": {
          "price_variance_pct": 12,
          "consumption_delta_pct": 180,
          "sla_breach_risk": 0.15,
          "licensing_shift_risk": 0.05
        }
      },
      {
        "id": "vendor_epsilon",
        "name": "Epsilon SaaS Platform",
        "category": "SaaS & Subscriptions",
        "baseline_metrics": {
          "price_variance_pct": 310,
          "consumption_delta_pct": 275,
          "sla_breach_risk": 0.60,
          "licensing_shift_risk": 0.92
        }
      }
    ]
  }
}
```

---

## backend/app.py

```python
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
    filename = (file_storage.filename or "").lower()

    if filename.endswith(".docx"):
        import io
        raw = file_storage.read()
        document = docx.Document(io.BytesIO(raw))
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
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

    return file_storage.read().decode("utf-8", errors="replace")


# ─────────────────────────────────────────────
# Thread-safe log buffer  (served by /api/logs)
# ─────────────────────────────────────────────
_log_lock = threading.Lock()
_log_buffer: list[dict] = []


def push_log(message: str, level: str = "INFO") -> None:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "message": message,
    }
    with _log_lock:
        _log_buffer.append(entry)
        if len(_log_buffer) > 1000:
            _log_buffer.pop(0)
    getattr(logging, level.lower(), logging.info)(message)


# ─────────────────────────────────────────────
# Dynamic Pydantic schema from risk_config.json
# ─────────────────────────────────────────────
def build_extraction_schema(config: dict) -> type:
    fields: dict = {}
    for param in config["parameters"]:
        fields[param["key"]] = (Optional[float], None)
    fields["confidence"] = (Optional[float], None)
    fields["notes"] = (Optional[str], None)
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
def extract_metrics_llm(text: str, doc_type: str, config: dict, vendor_name: str):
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
def generate_battlecard_llm(vendor_name, risk_score, severity, metrics, doc_type, config):
    push_log("Generating negotiation battlecard via LLM...")
    rem_cfg = config["remediation"]
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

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


def _rule_based_battlecard(vendor_name, risk_score, metrics, config):
    bullets = []
    param_map = {p["key"]: p for p in config["parameters"]}

    pv = metrics.get("price_variance_pct") or 0
    p = param_map.get("price_variance_pct", {})
    if pv >= p.get("threshold_critical", 200):
        bullets.append(
            f"- **Immediate Price Cap Clause**: Demand a 36-month price lock capping "
            f"annual increases at CPI+3%. The current {pv:.0f}% price variance exceeds "
            f"the {p.get('threshold_critical', 200):.0f}% critical threshold — escalate "
            f"to CFO review and pause PO approval pending written justification."
        )
    elif pv >= p.get("threshold_warn", 50):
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
    if sla >= p2.get("threshold_critical", 0.75):
        bullets.append(
            f"- **SLA Penalty & Termination Rights**: Negotiate tiered service credits "
            f"(10%→30% monthly fee) for uptime breaches. Insert auto-termination rights "
            f"if SLA is breached for 3+ consecutive months. Current breach risk: {sla:.0%}."
        )
    else:
        bullets.append(
            f"- **Governance & Audit Structure**: Add quarterly SLA compliance reporting "
            f"with third-party audit rights. Establish a joint steering committee with "
            f"30-day breach escalation and written remediation plans."
        )

    cd = metrics.get("consumption_delta_pct") or 0
    ls = metrics.get("licensing_shift_risk") or 0
    p3 = param_map.get("consumption_delta_pct", {})
    if cd >= p3.get("threshold_critical", 500) or ls > 0.7:
        bullets.append(
            f"- **Consumption Audit & Substitution Rights**: The {cd:.0f}% consumption "
            f"surge and {ls:.0%} licensing shift risk mandate quarterly reconciliation "
            f"with 60-day volume-tier repricing windows and a 180-day exit clause."
        )
    else:
        bullets.append(
            f"- **Volume Tier Renegotiation**: Use the {cd:.0f}% consumption growth as "
            f"leverage to negotiate improved volume-tiered pricing or a multi-year "
            f"commitment incentive at renewal."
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
    resources={r"/api/*": {"origins": [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
    ]}},
)


@app.route("/api/vendors", methods=["GET"])
def get_vendors():
    config = load_config()
    vendors = [
        {"id": v["id"], "name": v["name"], "category": v["category"]}
        for v in config["vendor_profiles"]["profiles"]
    ]
    return jsonify(vendors)


@app.route("/api/config", methods=["GET"])
def get_config():
    config = load_config()
    return jsonify({"parameters": config["parameters"], "classifier": config["classifier"]})


@app.route("/api/logs", methods=["GET"])
def get_logs():
    since = request.args.get("since", 0, type=int)
    with _log_lock:
        new_logs = _log_buffer[since:]
        total = len(_log_buffer)
    return jsonify({"logs": new_logs, "total": total})


@app.route("/api/audit", methods=["POST"])
def run_audit():
    config = load_config()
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
        (v for v in config["vendor_profiles"]["profiles"] if v["id"] == vendor_id), None
    )
    if not vendor:
        return jsonify({"error": f"Unknown vendor_id: {vendor_id}"}), 404

    vendor_name = vendor["name"]
    push_log(f"Vendor  : {vendor_name}")
    push_log(f"Category: {vendor['category']}")

    doc_texts: dict[str, str] = {}
    for file_key in ("contract", "po", "ola"):
        f = request.files.get(file_key)
        if f and f.filename:
            try:
                content = extract_text_from_file(f)
                ext = os.path.splitext(f.filename)[1].lower() or ".txt"
                doc_texts[file_key] = content
                push_log(f"Loaded {file_key.upper()} [{ext}]: '{f.filename}'  ({len(content):,} chars)")
            except Exception as e:
                push_log(f"Failed to parse {file_key} '{f.filename}': {e}", "ERROR")

    combined_text = "\n\n".join(f"[{k.upper()}]\n{v}" for k, v in doc_texts.items())

    if combined_text.strip():
        doc_type = classify_document(combined_text, config)
        data_source = "uploaded_documents"
    else:
        push_log("No documents uploaded — using vendor mock profile baseline", "WARN")
        doc_type = "Mock/Fallback"
        data_source = "mock_profile"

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

    push_log("Infilling missing metrics from vendor baseline profile...")
    for param in config["parameters"]:
        key = param["key"]
        if metrics.get(key) is None:
            baseline_value = vendor["baseline_metrics"].get(key)
            metrics[key] = baseline_value
            push_log(f"  {key} → {baseline_value} (from baseline)")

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

    if api_key:
        battlecard, bc_usage = generate_battlecard_llm(
            vendor_name, risk_score, severity, metrics, doc_type, config
        )
        total_input_tokens += bc_usage["input_tokens"]
        total_output_tokens += bc_usage["output_tokens"]
    else:
        push_log("Generating rule-based battlecard (no API key)")
        battlecard = _rule_based_battlecard(vendor_name, risk_score, metrics, config)

    elapsed = round(time.time() - start_time, 2)
    llm_cost = round(
        (total_input_tokens / 1_000_000 * 3.00) + (total_output_tokens / 1_000_000 * 15.00), 6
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

    with _log_lock:
        log_snapshot = _log_buffer[-30:]
    append_audit_trail({**result, "log_snapshot": log_snapshot})
    push_log("Audit trail appended → logs/audit_trail.jsonl")
    push_log("=" * 52)
    push_log(f"AUDIT COMPLETE — {severity} ({risk_score}/100)")
    push_log("=" * 52)

    return jsonify(result)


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
```

---

## frontend/package.json

```json
{
  "name": "contract-gap-analyzer-frontend",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "react-markdown": "^9.0.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.4",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.49",
    "tailwindcss": "^3.4.17",
    "vite": "^6.0.7"
  }
}
```

---

## frontend/vite.config.js

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:5001',
        changeOrigin: true,
      },
    },
  },
})
```

---

## frontend/tailwind.config.js

```js
/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        monokai: {
          bg:      '#272822',
          surface: '#3e3d32',
          text:    '#f8f8f2',
          green:   '#a6e22e',
          yellow:  '#e6db74',
          red:     '#f92672',
          blue:    '#66d9ef',
          purple:  '#ae81ff',
          orange:  '#fd971f',
        },
        severity: {
          critical: '#ef4444',
          high:     '#f97316',
          medium:   '#eab308',
          low:      '#22c55e',
        },
      },
      fontFamily: {
        mono: ['"JetBrains Mono"', '"Fira Code"', 'ui-monospace', 'monospace'],
      },
      animation: {
        'pulse-fast': 'pulse 0.8s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
    },
  },
  plugins: [],
}
```

---

## frontend/postcss.config.js

```js
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

---

## frontend/index.html

```html
<!doctype html>
<html lang="en" class="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Contract Gap Analyzer</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link
      href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&display=swap"
      rel="stylesheet"
    />
  </head>
  <body class="bg-gray-950 text-gray-100 antialiased">
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

---

## frontend/src/main.jsx

```jsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>
)
```

---

## frontend/src/index.css

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  * { box-sizing: border-box; }
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: #1a1a2e; }
  ::-webkit-scrollbar-thumb { background: #3e3d32; border-radius: 3px; }
  ::-webkit-scrollbar-thumb:hover { background: #66d9ef; }
}

@layer components {
  .panel {
    @apply bg-gray-900 border border-gray-800 rounded-xl p-4 shadow-xl;
  }
  .panel-header {
    @apply text-xs font-mono uppercase tracking-widest text-gray-500 mb-3 flex items-center gap-2;
  }
  .btn-primary {
    @apply bg-cyan-600 hover:bg-cyan-500 active:bg-cyan-700 text-white font-semibold
           py-2.5 px-5 rounded-lg transition-all duration-150 disabled:opacity-40
           disabled:cursor-not-allowed flex items-center gap-2 text-sm;
  }
  .file-input-label {
    @apply flex items-center gap-2 cursor-pointer border border-dashed border-gray-700
           rounded-lg px-3 py-2 text-sm text-gray-400 hover:border-cyan-600
           hover:text-cyan-400 transition-all duration-150 bg-gray-950;
  }
}
```

---

## frontend/src/App.jsx

```jsx
import { useState } from 'react'
import AuditControlPanel     from './components/AuditControlPanel'
import SystemConsole         from './components/SystemConsole'
import KpiRibbon             from './components/KpiRibbon'
import NegotiationBattlecard from './components/NegotiationBattlecard'
import ProcessingStats       from './components/ProcessingStats'

function SeverityPill({ severity }) {
  if (!severity) return null
  const colour = {
    CRITICAL: 'bg-severity-critical/20 text-severity-critical border-severity-critical/40',
    HIGH:     'bg-severity-high/20    text-severity-high    border-severity-high/40',
    MEDIUM:   'bg-severity-medium/20  text-severity-medium  border-severity-medium/40',
    LOW:      'bg-severity-low/20     text-severity-low     border-severity-low/40',
  }[severity] ?? 'bg-gray-800 text-gray-400 border-gray-700'

  return (
    <span className={`border text-[11px] font-bold font-mono rounded-full px-3 py-0.5 ${colour}`}>
      {severity}
    </span>
  )
}

export default function App() {
  const [isRunning, setIsRunning] = useState(false)
  const [result, setResult]       = useState(null)

  function handleAuditStart() {
    setIsRunning(true)
    setResult(null)
  }

  function handleAuditComplete(data) {
    setIsRunning(false)
    setResult(data)
  }

  return (
    <div className="min-h-screen bg-gray-950 flex flex-col">
      <header className="border-b border-gray-800 bg-gray-900/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-screen-xl mx-auto px-5 py-3 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-xl">🔍</span>
            <div>
              <h1 className="text-sm font-bold text-white leading-none">Contract Gap Analyzer</h1>
              <p className="text-[10px] text-gray-500 font-mono mt-0.5">
                Forensic Procurement Agent — ERP Migration Risk Engine
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            {isRunning && (
              <span className="text-[11px] font-mono text-monokai-yellow animate-pulse">● ANALYZING</span>
            )}
            {result && <SeverityPill severity={result.severity} />}
            <div className="h-2 w-2 rounded-full bg-monokai-green animate-pulse" title="Backend connected" />
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-screen-xl mx-auto w-full px-5 py-5">
        <div className="grid grid-cols-1 lg:grid-cols-[380px_1fr] gap-5 items-start">
          <div className="flex flex-col gap-5">
            <AuditControlPanel
              onAuditStart={handleAuditStart}
              onAuditComplete={handleAuditComplete}
              isRunning={isRunning}
            />
            <SystemConsole isRunning={isRunning} />
          </div>
          <div className="flex flex-col gap-5">
            {(result || isRunning) ? (
              <>
                <KpiRibbon metrics={result?.metrics} parameters={result?.parameters} riskScore={result?.risk_score} />
                <ProcessingStats result={result} />
                <NegotiationBattlecard result={result} />
              </>
            ) : (
              <EmptyState />
            )}
          </div>
        </div>
      </main>

      <footer className="border-t border-gray-900 text-center text-[10px] text-gray-700 font-mono py-3">
        Contract Gap Analyzer · Configuration-Driven · Powered by Claude AI
      </footer>
    </div>
  )
}

function EmptyState() {
  return (
    <div className="panel flex flex-col items-center justify-center min-h-[480px] gap-4 text-center">
      <div className="text-5xl opacity-20">📊</div>
      <div>
        <p className="text-sm text-gray-400 font-semibold">No audit results yet</p>
        <p className="text-xs text-gray-600 font-mono mt-1 max-w-xs">
          Select a vendor, optionally upload documents, then click
          <span className="text-cyan-500"> Run Gap Analysis</span>.
        </p>
      </div>
      <div className="grid grid-cols-2 gap-3 w-full max-w-sm mt-2">
        {['Price Variance %', 'Consumption Delta %', 'SLA Breach Risk', 'Licensing Shift Risk'].map(kpi => (
          <div key={kpi} className="bg-gray-900 border border-gray-800 rounded-xl p-3 opacity-30">
            <p className="text-[10px] text-gray-500 font-mono">{kpi}</p>
            <p className="text-2xl font-bold text-gray-700 mt-1">—</p>
          </div>
        ))}
      </div>
    </div>
  )
}
```

---

## frontend/src/components/AuditControlPanel.jsx

```jsx
import { useEffect, useRef, useState } from 'react'

const FILE_SLOTS = [
  { key: 'contract', label: 'Contract',       icon: '📄', hint: '.docx · .pdf · .txt' },
  { key: 'po',       label: 'Purchase Order', icon: '🧾', hint: '.docx · .pdf · .txt' },
  { key: 'ola',      label: 'OLA / SLA',      icon: '📋', hint: '.docx · .pdf · .txt' },
]

export default function AuditControlPanel({ onAuditStart, onAuditComplete, isRunning }) {
  const [vendors, setVendors]   = useState([])
  const [vendorId, setVendorId] = useState('')
  const [files, setFiles]       = useState({ contract: null, po: null, ola: null })
  const [error, setError]       = useState(null)
  const fileRefs = { contract: useRef(), po: useRef(), ola: useRef() }

  useEffect(() => {
    fetch('/api/vendors')
      .then(r => r.json())
      .then(data => {
        setVendors(data)
        if (data.length) setVendorId(data[0].id)
      })
      .catch(() => setError('Cannot reach backend — is Flask running on :5001?'))
  }, [])

  function handleFileChange(key, e) {
    const file = e.target.files?.[0] ?? null
    setFiles(prev => ({ ...prev, [key]: file }))
  }

  function clearFile(key) {
    setFiles(prev => ({ ...prev, [key]: null }))
    if (fileRefs[key].current) fileRefs[key].current.value = ''
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError(null)
    if (!vendorId) { setError('Select a vendor first.'); return }

    const fd = new FormData()
    fd.append('vendor_id', vendorId)
    Object.entries(files).forEach(([k, f]) => { if (f) fd.append(k, f) })

    onAuditStart()
    try {
      const res  = await fetch('/api/audit', { method: 'POST', body: fd })
      const data = await res.json()
      if (!res.ok) throw new Error(data.error ?? `HTTP ${res.status}`)
      onAuditComplete(data)
    } catch (err) {
      setError(err.message)
      onAuditComplete(null)
    }
  }

  const selectedVendor = vendors.find(v => v.id === vendorId)

  return (
    <div className="panel flex flex-col gap-4">
      <div className="panel-header">
        <span className="w-1.5 h-4 bg-cyan-500 rounded-full inline-block" />
        Audit Control Panel
      </div>

      {error && (
        <div className="bg-red-950 border border-red-800 text-red-300 text-xs rounded-lg px-3 py-2 font-mono">
          ⚠ {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex flex-col gap-5">
        <div>
          <label className="block text-xs text-gray-400 mb-1.5 font-mono uppercase tracking-wider">Vendor</label>
          <select
            value={vendorId}
            onChange={e => setVendorId(e.target.value)}
            disabled={isRunning}
            className="w-full bg-gray-950 border border-gray-700 text-gray-100 text-sm
                       rounded-lg px-3 py-2.5 focus:outline-none focus:border-cyan-500
                       disabled:opacity-50 appearance-none"
          >
            {vendors.map(v => <option key={v.id} value={v.id}>{v.name}</option>)}
          </select>
          {selectedVendor && (
            <p className="mt-1 text-[11px] text-gray-500 font-mono">{selectedVendor.category}</p>
          )}
        </div>

        <div>
          <label className="block text-xs text-gray-400 mb-2 font-mono uppercase tracking-wider">
            Documents (optional — enables LLM extraction)
          </label>
          <div className="flex flex-col gap-2">
            {FILE_SLOTS.map(({ key, label, icon, hint }) => (
              <div key={key} className="flex items-center gap-2">
                <label className="file-input-label flex-1 min-w-0">
                  <span className="text-base shrink-0">{icon}</span>
                  <span className="truncate">
                    {files[key] ? files[key].name : `${label} — ${hint}`}
                  </span>
                  <input
                    ref={fileRefs[key]}
                    type="file"
                    accept=".txt,.pdf,.doc,.docx,.md"
                    className="hidden"
                    disabled={isRunning}
                    onChange={e => handleFileChange(key, e)}
                  />
                </label>
                {files[key] && (
                  <button
                    type="button"
                    onClick={() => clearFile(key)}
                    className="text-gray-600 hover:text-red-400 transition-colors text-lg leading-none shrink-0"
                    title="Clear"
                  >×</button>
                )}
              </div>
            ))}
          </div>
          <p className="mt-2 text-[11px] text-gray-600 font-mono">
            Without documents, vendor baseline mock data is used.
          </p>
        </div>

        <button type="submit" disabled={isRunning || !vendorId} className="btn-primary w-full justify-center">
          {isRunning ? (
            <>
              <span className="inline-block w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
              Analyzing…
            </>
          ) : (
            <><span>⚡</span> Run Gap Analysis</>
          )}
        </button>
      </form>
    </div>
  )
}
```

---

## frontend/src/components/SystemConsole.jsx

```jsx
import { useEffect, useRef, useState } from 'react'

const LEVEL_STYLE = {
  INFO:  'text-monokai-green',
  WARN:  'text-monokai-yellow',
  ERROR: 'text-monokai-red',
  DEBUG: 'text-monokai-blue',
}

const LEVEL_PREFIX = {
  INFO:  '●',
  WARN:  '▲',
  ERROR: '✖',
  DEBUG: '◆',
}

export default function SystemConsole({ isRunning }) {
  const [logs, setLogs]     = useState([])
  const [cursor, setCursor] = useState(0)
  const [paused, setPaused] = useState(false)
  const bottomRef           = useRef(null)
  const intervalRef         = useRef(null)

  useEffect(() => {
    function poll() {
      fetch(`/api/logs?since=${cursor}`)
        .then(r => r.json())
        .then(({ logs: newLogs, total }) => {
          if (newLogs.length) {
            setLogs(prev => [...prev, ...newLogs].slice(-500))
            setCursor(total)
          }
        })
        .catch(() => {})
    }
    intervalRef.current = setInterval(poll, 500)
    return () => clearInterval(intervalRef.current)
  }, [cursor])

  useEffect(() => {
    if (!paused) bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs, paused])

  function handleScroll(e) {
    const el = e.currentTarget
    const atBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 40
    setPaused(!atBottom)
  }

  return (
    <div className="panel flex flex-col h-72">
      <div className="panel-header justify-between">
        <div className="flex items-center gap-2">
          <span className="w-1.5 h-4 bg-monokai-green rounded-full inline-block" />
          System Console
          {isRunning && (
            <span className="text-monokai-yellow animate-pulse-fast text-[10px] ml-1">● LIVE</span>
          )}
        </div>
        <div className="flex items-center gap-3">
          {paused && <span className="text-[10px] text-monokai-yellow">PAUSED ↑</span>}
          <button
            onClick={() => { setPaused(false); bottomRef.current?.scrollIntoView() }}
            className="text-[10px] text-gray-600 hover:text-cyan-400 transition-colors"
          >↓ end</button>
          <button
            onClick={() => setLogs([])}
            className="text-[10px] text-gray-600 hover:text-red-400 transition-colors"
          >clear</button>
        </div>
      </div>

      <div
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto font-mono text-[11px] leading-5 bg-monokai-bg rounded-lg px-3 py-2"
        style={{ fontFamily: '"JetBrains Mono", "Fira Code", monospace' }}
      >
        {logs.length === 0 ? (
          <p className="text-gray-600 italic mt-2">Waiting for backend events… Run an audit to start streaming.</p>
        ) : (
          logs.map((entry, i) => {
            const levelStyle = LEVEL_STYLE[entry.level] ?? 'text-monokai-text'
            const prefix     = LEVEL_PREFIX[entry.level] ?? '·'
            const time       = entry.ts ? entry.ts.slice(11, 23) : ''
            return (
              <div key={i} className="flex gap-2 hover:bg-monokai-surface/30 rounded px-1">
                <span className="text-gray-600 shrink-0 select-none">{time}</span>
                <span className={`${levelStyle} shrink-0 select-none w-4`}>{prefix}</span>
                <span className="text-monokai-text break-all">{entry.message}</span>
              </div>
            )
          })
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  )
}
```

---

## frontend/src/components/KpiRibbon.jsx

```jsx
function calcNormalized(value, warn, critical) {
  if (value === null || value === undefined) return 0
  if (value >= critical) return 1.0
  if (value >= warn) return 0.5 + 0.5 * (value - warn) / Math.max(critical - warn, 1e-9)
  return 0.5 * value / Math.max(warn, 1e-9)
}

function calcContribution(value, param) {
  return param.weight * calcNormalized(value, param.threshold_warn, param.threshold_critical) * 100
}

const PARAM_COLORS = ['#a6e22e', '#e6db74', '#66d9ef', '#f92672']

function getSeverityClass(value, param) {
  if (value === null || value === undefined) return 'border-gray-800 bg-gray-900/50'
  if (value >= param.threshold_critical) return 'border-severity-critical/60 bg-red-950/40'
  if (value >= param.threshold_warn)     return 'border-severity-medium/60 bg-yellow-950/30'
  return 'border-severity-low/60 bg-green-950/30'
}

function getValueClass(value, param) {
  if (value === null || value === undefined) return 'text-gray-500'
  if (value >= param.threshold_critical) return 'text-severity-critical'
  if (value >= param.threshold_warn)     return 'text-severity-medium'
  return 'text-severity-low'
}

function getBadge(value, param) {
  if (value === null || value === undefined) return { label: 'N/A', cls: 'bg-gray-800 text-gray-500' }
  if (value >= param.threshold_critical) return { label: 'CRITICAL', cls: 'bg-red-900 text-red-300' }
  if (value >= param.threshold_warn)     return { label: 'WARN',     cls: 'bg-yellow-900 text-yellow-300' }
  return { label: 'OK', cls: 'bg-green-900 text-green-300' }
}

function formatValue(value, param) {
  if (value === null || value === undefined) return '—'
  if (param.format === 'percent') return `${value.toFixed(1)}%`
  if (param.format === 'score')   return value.toFixed(2)
  return value.toFixed(2)
}

function MiniBar({ value, warn, critical }) {
  if (value === null || value === undefined) return null
  const pct = Math.min((value / critical) * 100, 100)
  const barClass = value >= critical ? 'bg-severity-critical'
    : value >= warn ? 'bg-severity-medium' : 'bg-severity-low'
  return (
    <div className="mt-2 h-1 w-full bg-gray-800 rounded-full overflow-hidden">
      <div className={`h-full rounded-full transition-all duration-700 ${barClass}`} style={{ width: `${pct}%` }} />
    </div>
  )
}

function ScoreDecomposition({ parameters, metrics, totalScore }) {
  const rows = parameters.map((param, i) => {
    const value   = metrics?.[param.key] ?? null
    const norm    = calcNormalized(value, param.threshold_warn, param.threshold_critical)
    const pts     = param.weight * norm * 100
    const maxPts  = param.weight * 100
    const fillPct = (pts / maxPts) * 100
    const color   = PARAM_COLORS[i % PARAM_COLORS.length]
    return { param, value, norm, pts, maxPts, fillPct, color }
  })

  const severityLabel = totalScore >= 75 ? 'CRITICAL' : totalScore >= 50 ? 'HIGH' : totalScore >= 25 ? 'MEDIUM' : 'LOW'
  const severityColor = { CRITICAL: '#ef4444', HIGH: '#f97316', MEDIUM: '#eab308', LOW: '#22c55e' }[severityLabel]

  return (
    <div className="mt-4 pt-4 border-t border-gray-800 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-[10px] font-mono uppercase tracking-widest text-gray-600">Score Decomposition</p>
        <div className="flex items-center gap-2">
          <span className="text-[9px] font-bold font-mono uppercase rounded-full px-2 py-0.5"
            style={{ backgroundColor: `${severityColor}20`, color: severityColor, border: `1px solid ${severityColor}40` }}>
            {severityLabel}
          </span>
          <span className="text-xl font-bold font-mono text-white leading-none">
            {totalScore}<span className="text-xs text-gray-500 font-normal">/100</span>
          </span>
        </div>
      </div>

      {rows.map(({ param, value, norm, pts, maxPts, fillPct, color }) => (
        <div key={param.key}>
          <div className="flex items-center justify-between mb-1 gap-2">
            <div className="flex items-center gap-1.5 min-w-0">
              <span className="inline-block w-1.5 h-1.5 rounded-full shrink-0" style={{ backgroundColor: color }} />
              <span className="text-[9px] font-mono text-gray-400 truncate">{param.label}</span>
            </div>
            <div className="flex items-center gap-1 shrink-0 text-[9px] font-mono">
              <span className="text-gray-600">norm</span>
              <span className="text-gray-300">{norm.toFixed(2)}</span>
              <span className="text-gray-700">×</span>
              <span className="text-gray-600">w</span>
              <span className="text-gray-300">{param.weight}</span>
              <span className="text-gray-700">=</span>
              <span className="font-bold" style={{ color }}>{pts.toFixed(1)} pts</span>
              <span className="text-gray-700 ml-1">/ {maxPts.toFixed(0)} max</span>
            </div>
          </div>
          <div className="h-2 w-full bg-gray-800 rounded-full overflow-hidden">
            <div className="h-full rounded-full transition-all duration-700"
              style={{ width: `${fillPct}%`, backgroundColor: color }} />
          </div>
        </div>
      ))}

      <div className="pt-1">
        <div className="flex items-center justify-between mb-1">
          <span className="text-[9px] font-mono text-gray-600 uppercase tracking-widest">Composite</span>
          <span className="text-[9px] font-mono text-gray-500">Σ(weight × norm) × 100</span>
        </div>
        <div className="h-2.5 w-full bg-gray-800 rounded-full overflow-hidden">
          <div className="h-full rounded-full transition-all duration-700"
            style={{ width: `${totalScore}%`, backgroundColor: severityColor }} />
        </div>
        <div className="flex justify-between mt-1 text-[9px] font-mono text-gray-700">
          <span>0</span><span>25 MEDIUM</span><span>50 HIGH</span><span>75 CRITICAL</span><span>100</span>
        </div>
      </div>
    </div>
  )
}

export default function KpiRibbon({ metrics, parameters, riskScore }) {
  if (!parameters?.length) return null

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="w-1.5 h-4 bg-purple-500 rounded-full inline-block" />
        Risk KPI Ribbon
        <span className="ml-auto text-[10px] text-gray-600">{parameters.length} parameters</span>
      </div>

      <div className="grid grid-cols-2 gap-3">
        {parameters.map((param, i) => {
          const value = metrics?.[param.key] ?? null
          const badge = getBadge(value, param)
          const norm  = calcNormalized(value, param.threshold_warn, param.threshold_critical)
          const pts   = calcContribution(value, param)
          const color = PARAM_COLORS[i % PARAM_COLORS.length]

          return (
            <div key={param.key}
              className={`rounded-xl border p-3 transition-all duration-300 ${getSeverityClass(value, param)}`}>
              <div className="flex items-start justify-between gap-1 mb-1">
                <span className="text-[11px] text-gray-400 font-mono leading-tight">{param.label}</span>
                <span className={`text-[9px] font-bold uppercase rounded px-1.5 py-0.5 shrink-0 ${badge.cls}`}>
                  {badge.label}
                </span>
              </div>
              <div className={`text-2xl font-bold font-mono leading-none ${getValueClass(value, param)}`}>
                {formatValue(value, param)}
              </div>
              <div className="mt-1 flex gap-2 text-[9px] text-gray-600 font-mono">
                <span>warn&gt;{param.threshold_warn}{param.unit === '%' ? '%' : ''}</span>
                <span>·</span>
                <span>crit&gt;{param.threshold_critical}{param.unit === '%' ? '%' : ''}</span>
                <span>·</span>
                <span>w={param.weight}</span>
              </div>
              <MiniBar value={value} warn={param.threshold_warn} critical={param.threshold_critical} />
              {value !== null && (
                <div className="mt-1.5 flex items-center justify-between text-[9px] font-mono">
                  <span className="text-gray-600">norm <span style={{ color }}>{norm.toFixed(2)}</span></span>
                  <span className="text-gray-500"><span className="text-white font-semibold">{pts.toFixed(1)}</span> pts</span>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {riskScore != null && (
        <ScoreDecomposition parameters={parameters} metrics={metrics} totalScore={riskScore} />
      )}
    </div>
  )
}
```

---

## frontend/src/components/NegotiationBattlecard.jsx

```jsx
import ReactMarkdown from 'react-markdown'

const SEVERITY_CONFIG = {
  CRITICAL: { ring: 'ring-severity-critical',  bg: 'bg-red-950/60',    text: 'text-severity-critical',  icon: '🔴', glow: 'shadow-red-900/50' },
  HIGH:     { ring: 'ring-severity-high',       bg: 'bg-orange-950/60', text: 'text-severity-high',      icon: '🟠', glow: 'shadow-orange-900/50' },
  MEDIUM:   { ring: 'ring-severity-medium',     bg: 'bg-yellow-950/60', text: 'text-severity-medium',    icon: '🟡', glow: 'shadow-yellow-900/50' },
  LOW:      { ring: 'ring-severity-low',        bg: 'bg-green-950/60',  text: 'text-severity-low',       icon: '🟢', glow: 'shadow-green-900/50' },
}

function RiskGauge({ score }) {
  const pct = Math.min(score, 100)
  const cfg = score >= 75 ? SEVERITY_CONFIG.CRITICAL
    : score >= 50 ? SEVERITY_CONFIG.HIGH
    : score >= 25 ? SEVERITY_CONFIG.MEDIUM
    : SEVERITY_CONFIG.LOW

  const radius = 54
  const circumference = Math.PI * radius
  const dash = (pct / 100) * circumference

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width="140" height="78" viewBox="0 0 140 78">
        <path d="M 10 70 A 60 60 0 0 1 130 70" fill="none" stroke="#1f2937" strokeWidth="10" strokeLinecap="round" />
        <path d="M 10 70 A 60 60 0 0 1 130 70" fill="none" stroke="currentColor" strokeWidth="10"
          strokeLinecap="round" strokeDasharray={`${dash} ${circumference}`}
          className={cfg.text} style={{ transition: 'stroke-dasharray 0.8s ease' }} />
        <text x="70" y="65" textAnchor="middle" className="font-mono" fontSize="22" fontWeight="bold" fill="currentColor">
          <tspan className={cfg.text} fill="currentColor">{score}</tspan>
        </text>
        <text x="70" y="76" textAnchor="middle" fontSize="9" fill="#6b7280">/100</text>
      </svg>
    </div>
  )
}

export default function NegotiationBattlecard({ result }) {
  if (!result) {
    return (
      <div className="panel flex flex-col items-center justify-center h-full min-h-48 text-gray-700 gap-2">
        <span className="text-3xl">🛡️</span>
        <p className="text-xs font-mono">Run an audit to generate a battlecard</p>
      </div>
    )
  }

  const { vendor_name, risk_score, severity, battlecard, doc_type, data_source, run_id, timestamp } = result
  const cfg = SEVERITY_CONFIG[severity] ?? SEVERITY_CONFIG.LOW

  return (
    <div className={`panel flex flex-col gap-4 ring-1 shadow-xl ${cfg.ring} ${cfg.glow}`}>
      <div className="panel-header justify-between">
        <div className="flex items-center gap-2">
          <span className="w-1.5 h-4 bg-orange-500 rounded-full inline-block" />
          Negotiation Battlecard
        </div>
        <span className="text-[9px] text-gray-700 font-mono">{run_id}</span>
      </div>

      <div className={`rounded-xl ${cfg.bg} p-4 flex items-center justify-between gap-4`}>
        <div className="min-w-0">
          <p className="text-[10px] text-gray-500 font-mono uppercase tracking-wider mb-0.5">Vendor</p>
          <p className="text-base font-bold text-white leading-tight truncate">{vendor_name}</p>
          <div className="mt-2 flex flex-wrap gap-2">
            <span className="text-[10px] font-mono bg-gray-900 text-gray-400 rounded px-2 py-0.5">{doc_type}</span>
            <span className="text-[10px] font-mono bg-gray-900 text-gray-500 rounded px-2 py-0.5">
              {data_source === 'mock_profile' ? '⚠ mock data' : '📄 extracted'}
            </span>
          </div>
        </div>
        <div className="shrink-0 flex flex-col items-center gap-0.5">
          <RiskGauge score={risk_score} />
          <span className={`text-xs font-bold font-mono uppercase ${cfg.text}`}>{cfg.icon} {severity}</span>
        </div>
      </div>

      <div>
        <p className="text-[10px] font-mono uppercase tracking-widest text-gray-600 mb-2">Remediation Actions</p>
        <div className="prose prose-invert prose-sm max-w-none
                        prose-p:text-gray-300 prose-li:text-gray-300
                        prose-strong:text-cyan-300 prose-strong:font-semibold
                        prose-ul:my-1 prose-li:my-0.5 text-[13px] leading-relaxed">
          <ReactMarkdown>{battlecard}</ReactMarkdown>
        </div>
      </div>

      <div className="border-t border-gray-800 pt-2 flex justify-between text-[10px] text-gray-700 font-mono">
        <span>Generated {new Date(timestamp).toLocaleString()}</span>
        <span>Contract Gap Analyzer</span>
      </div>
    </div>
  )
}
```

---

## frontend/src/components/ProcessingStats.jsx

```jsx
export default function ProcessingStats({ result }) {
  if (!result) return null

  const { processing_time_seconds, llm_cost_usd, token_usage } = result

  if (!token_usage?.total_tokens && !processing_time_seconds) return null

  const formatCost = (usd) => {
    if (usd === 0) return '$0.00'
    if (usd < 0.001) return `$${(usd * 1000).toFixed(4)}m`
    return `$${usd.toFixed(4)}`
  }

  const isMock = token_usage?.total_tokens === 0

  return (
    <div className="panel py-3 px-4">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <p className="text-[10px] font-mono uppercase tracking-widest text-gray-600">Processing Stats</p>
        {isMock && (
          <span className="text-[10px] font-mono text-yellow-600 bg-yellow-950/40 rounded px-2 py-0.5">
            ⚠ mock — no LLM calls
          </span>
        )}
      </div>
      <div className="mt-2 grid grid-cols-3 gap-3">
        <div className="bg-gray-900/80 rounded-lg p-2.5 text-center">
          <p className="text-[9px] font-mono text-gray-600 uppercase tracking-wider mb-1">Time</p>
          <p className="text-base font-bold font-mono text-monokai-blue leading-none">
            {processing_time_seconds != null ? `${processing_time_seconds}s` : '—'}
          </p>
          <p className="text-[9px] text-gray-700 font-mono mt-0.5">wall clock</p>
        </div>
        <div className="bg-gray-900/80 rounded-lg p-2.5 text-center">
          <p className="text-[9px] font-mono text-gray-600 uppercase tracking-wider mb-1">API Cost</p>
          <p className="text-base font-bold font-mono text-monokai-green leading-none">
            {llm_cost_usd != null ? formatCost(llm_cost_usd) : '—'}
          </p>
          <p className="text-[9px] text-gray-700 font-mono mt-0.5">claude-sonnet-4-6</p>
        </div>
        <div className="bg-gray-900/80 rounded-lg p-2.5 text-center">
          <p className="text-[9px] font-mono text-gray-600 uppercase tracking-wider mb-1">Tokens</p>
          <p className="text-base font-bold font-mono text-monokai-yellow leading-none">
            {token_usage?.total_tokens != null ? token_usage.total_tokens.toLocaleString() : '—'}
          </p>
          <p className="text-[9px] text-gray-700 font-mono mt-0.5">
            {token_usage ? `${token_usage.input_tokens.toLocaleString()} in / ${token_usage.output_tokens.toLocaleString()} out` : ''}
          </p>
        </div>
      </div>
    </div>
  )
}
```

---

## mock-data/alpha/contract.txt

```
MASTER SOFTWARE LICENSE AGREEMENT
Parties: Acme Corp ("Customer") and Alpha Systems Ltd ("Vendor")
Effective Date: January 1, 2022  |  Renewal Date: January 1, 2024

SECTION 1 — LICENSING MODEL

Original Agreement (2022):
  License Type:    Perpetual Enterprise License
  Scope:           250 named user seats, unlimited internal use
  Coverage:        ERP Core Module + Analytics Suite

2024 Renewal — AMENDED TERMS:
  License Type:    Annual Subscription (consumption-based metering)
  Scope:           Per-seat PLUS per-API-call overage billing
  Included quota:  5,000,000 API calls/month
  Overage rate:    $0.004 per API call above 5,000,000 threshold
  Current seats licensed: 850

SECTION 2 — PRICING

2022 Baseline Pricing:
  Seat fee:        $120.00 per user per month
  Total monthly:   $30,000.00 (250 seats)
  Annual contract: $360,000.00

2024 Renewal Pricing:
  Seat fee:        $380.00 per user per month
  Total monthly:   $323,000.00 (850 seats)
  Overage (January 2024 actual): $93,480.00
    Basis: 28,700,000 API calls billed; 5,000,000 included; 23,700,000 overage
    Overage charge: 23,700,000 x $0.004
  Total monthly with overage: $416,480.00

SECTION 3 — CONSUMPTION BASELINE

2022 Baseline Consumption:
  API calls/month:  4,200,000
  Active users:     210 of 250 seats

2024 Current Consumption:
  API calls/month:  28,700,000
  Active users:     847 of 850 seats

SECTION 4 — PAYMENT TERMS

Payment terms: Net 30
Invoice frequency: Monthly
Auto-renewal: Yes, 30-day opt-out window

SECTION 5 — TERMINATION

Vendor termination rights: 30 days written notice
Customer termination rights: 180 days written notice
Early termination fee: 50% of remaining contract value
```

## mock-data/alpha/po.txt

```
PURCHASE ORDER
PO Number:    PO-2024-ALP-00847
Issue Date:   March 15, 2024
Buyer:        Acme Corp Procurement — ERP Division
Supplier:     Alpha Systems Ltd, Vendor ID: ALPH-0042

LINE ITEMS

Line  SKU              Description                    Qty         Unit Price    Line Total
001   ALP-SEAT-ENT    Enterprise Seat License         850         $380.00/mo    $323,000.00
002   ALP-API-BASE    Base API Quota (5M calls/mo)    1           $0.00         $0.00
003   ALP-API-OVER    API Overage                     23,700,000  $0.004/call   $94,800.00
004   ALP-STOR-TB     Cloud Storage (89 TB)           89          $0.15/GB      $13,350.00
005   ALP-SUPP-P1     Priority Support Tier 1         1           $8,500.00/mo  $8,500.00

                                             Total Due: $439,650.00

REFERENCE: PREVIOUS PERIOD

Previous PO: PO-2022-ALP-00103 (January 2022)
  250 perpetual seats at $120.00/unit = $30,000.00/month
  No API overage charges under perpetual model

Previous monthly total: $30,000.00

APPROVAL CHAIN

Requested by: Sarah Chen, VP Engineering
Status: PENDING CFO APPROVAL (value exceeds $400,000 threshold)
Finance note: Significant increase in monthly vendor spend. Procurement review required.
```

## mock-data/alpha/ola.txt

```
OPERATIONAL LEVEL AGREEMENT (OLA)
Service: Alpha Systems ERP Platform
OLA Version: 3.2 (Amended January 2024)  |  Supersedes: OLA v2.1 (2022)

SECTION A — AVAILABILITY & UPTIME

A1. Monthly Uptime Commitment
    Current OLA (2024):   99.5% monthly uptime
    Previous OLA (2022):  99.95% monthly uptime
    At 99.5% uptime, allowable downtime is 3.65 hours/month.
    At 99.95%, allowable downtime was 21.9 minutes/month.

A2. Planned Maintenance Windows
    Duration:  Up to 6 hours per month
    Notice:    48-hour advance notification (was 7-day in 2022 OLA)

SECTION B — INCIDENT RESPONSE

B1. Response Times

    Severity   2022 OLA Response   2024 OLA Response
    P1 (Crit)  15 minutes          2 hours
    P2 (High)  1 hour              8 hours
    P3 (Med)   4 hours             48 hours
    P4 (Low)   24 hours            10 business days

B2. Recovery Objectives
    RTO: 48 hours (was 4 hours in 2022)
    RPO: 24 hours (was 1 hour in 2022)

SECTION C — PERFORMANCE

C1. Latency
    API p99:   500ms (was 80ms in 2022)
    Dashboard: 8 seconds (was 2 seconds in 2022)

C2. Throughput
    Concurrent users: 1,000 (was 2,500 in 2022)

SECTION D — SERVICE CREDITS

D1. No service credit provisions are defined in the 2024 OLA amendment.
    All credit provisions from OLA v2.1 (2022) have been removed.
    Customer must raise disputes via formal arbitration.

D2. Vendor is not obligated to provide written remediation plans.
    No cure period defined for recurring SLA breaches.

D3. Customer has no contractual right to audit Vendor infrastructure.
```

## mock-data/beta/contract.txt

```
CLOUD INFRASTRUCTURE SERVICES AGREEMENT
Parties: Acme Corp ("Customer") and Beta Infrastructure Co ("Vendor")
Effective Date: June 1, 2021  |  Current Term: June 2024 – May 2025

SECTION 1 — SERVICE DESCRIPTION

Beta Infrastructure Co provides cloud compute, managed Kubernetes,
object storage, and CDN services for Acme Corp ERP migration workloads.

SECTION 2 — PRICING & RATE CARD

2021 Baseline Rates:
  Compute (vCPU-hour):   $0.048/vCPU-hour
  Memory (GB-hour):      $0.006/GB-hour
  Storage (GB-month):    $0.021/GB-month
  Egress (GB):           $0.08/GB
  Managed K8s cluster:   $0.10/hour per node

2024 Rate Card (current):
  Compute (vCPU-hour):   $0.052/vCPU-hour
  Memory (GB-hour):      $0.0065/GB-hour
  Storage (GB-month):    $0.023/GB-month
  Egress (GB):           $0.085/GB
  Managed K8s cluster:   $0.11/hour per node

SECTION 3 — CONSUMPTION HISTORY

2021 Baseline (monthly average, Q3 2021):
  Compute:   1,200 vCPU-hours/month
  Memory:    4,800 GB-hours/month
  Storage:   8,000 GB
  Egress:    500 GB/month
  K8s nodes: 6 nodes

2024 Current (monthly average, Q1 2024):
  Compute:   9,800 vCPU-hours/month
  Memory:    38,400 GB-hours/month
  Storage:   126,000 GB
  Egress:    31,000 GB/month
  K8s nodes: 48 nodes

Primary driver: ERP migration data lake and real-time analytics expansion.

SECTION 4 — SPEND SUMMARY

2021 Monthly Bill: $3,847.00
2024 Monthly Bill: $98,742.00

SECTION 5 — VOLUME COMMITMENTS

Current: Month-to-month, no committed use discounts active.
Beta's committed use programme offers 30-45% discount for 12-month commitments.
Customer has not enrolled as of the date of this agreement.
```

## mock-data/beta/po.txt

```
PURCHASE ORDER — CLOUD SERVICES
PO Number:    PO-2024-BET-01124
Issue Date:   April 1, 2024
Buyer:        Acme Corp — Cloud Centre of Excellence
Supplier:     Beta Infrastructure Co, Account ID: ACME-BETA-7791

LINE ITEMS — MARCH 2024 ACTUALS

Line  SKU               Description                Qty       Unit Price  Line Total
001   BIC-COMPUTE       vCPU-hours                 9,800     $0.052      $509.60
002   BIC-MEMORY        GB-hours (memory)          38,400    $0.0065     $249.60
003   BIC-STORAGE       GB-month (storage)         126,000   $0.023      $2,898.00
004   BIC-EGRESS        Data egress (GB)           31,000    $0.085      $2,635.00
005   BIC-K8S-NODE      Managed K8s node-hours     34,560    $0.11       $3,801.60
006   BIC-SUPPORT-BUS   Business support tier      1         $8,500.00   $8,500.00

                                             Monthly total:  $98,742.00
                                             Annual run rate: $1,184,904.00

REFERENCE: PREVIOUS PERIOD

Previous PO: PO-2021-BET-00203 (Q3 2021)
  Total monthly spend: $3,847.00
  Annual run rate:     $46,164.00

PROCUREMENT NOTES

- No committed use discounts active despite sustained compute growth
- Committed use enrolment available via Beta account team
- Egress volumes (31,000 GB/month) may warrant architecture review
```

## mock-data/beta/ola.txt

```
OPERATIONAL LEVEL AGREEMENT — CLOUD INFRASTRUCTURE
Service: Beta Infrastructure Co — Managed Cloud Platform
OLA Reference: OLA-ACME-BIC-2024

SECTION A — AVAILABILITY

A1. Service Availability SLA
    Compute:          99.99% monthly
    Object Storage:   99.999% monthly
    Managed K8s:      99.95% per cluster per month
    Load Balancer:    99.99% monthly

A2. Credit Schedule
    Uptime < 99.99%:  10% credit on compute charges
    Uptime < 99.9%:   25% credit on compute charges
    Uptime < 99.0%:   50% credit on compute charges

A3. Measurement
    Verified via Beta's public status page and agreed third-party monitoring.

SECTION B — INCIDENT MANAGEMENT

B1. Response Times
    P1 (service down):    15 minutes
    P2 (degraded):        1 hour
    P3 (minor):           4 business hours
    P4 (query):           1 business day

B2. Post-Incident
    RCA within 5 business days for P1/P2.
    Remediation plan within 10 business days.
    Written post-incident report available on request.

B3. Recovery Objectives
    RTO (K8s): 15 minutes (automated failover)
    RPO:       15 minutes (snapshot frequency)

SECTION C — PERFORMANCE

C1. Latency SLA
    API control plane p99:  200ms
    Object storage GET p99: 100ms
    CDN edge p99:           50ms
    Penalty: 5% credit if p99 exceeded for more than 1% of monthly requests.

SECTION D — COMMERCIAL MODEL

Pricing model: Pure consumption-based billing, unchanged since June 2021.
No subscription minimums or per-seat components.
```

## mock-data/gamma/contract.txt

```
PROFESSIONAL SERVICES MASTER AGREEMENT
Parties: Acme Corp ("Client") and Gamma Consulting Group ("Consultant")
Effective Date: March 1, 2022  |  Current SOW: SOW-2024-07

SECTION 1 — SERVICES

Gamma Consulting Group provides ERP implementation consulting, change
management, and training for the Acme Corp SAP S/4 migration programme.

SECTION 2 — RATE CARD

2022 Baseline Rates (MSA v1.0):
  Principal Consultant:   $185/hour
  Senior Consultant:      $145/hour
  Associate Consultant:   $95/hour
  Project Manager:        $165/hour
  Training Specialist:    $110/hour

2024 Revised Rates (SOW-2024-07, effective April 2024):
  Principal Consultant:   $245/hour
  Senior Consultant:      $195/hour
  Associate Consultant:   $135/hour
  Project Manager:        $225/hour
  Training Specialist:    $150/hour

SECTION 3 — CONSUMPTION (HOURS BILLED)

2022 Baseline (Q2 2022 monthly average per PO-2022-GAM-00104):
  Total hours billed per month: 480
  Monthly billing:              $69,600.00

2024 Current (Q1 2024 monthly average per PO-2024-GAM-00392):
  Total hours billed per month: 920
  Monthly billing:              $178,400.00

Note: Hours growth attributed to expanded SAP scope and parallel go-live
streams. Change request CR-2024-047 (training workstream) is pending
Client approval and not yet reflected in billing.

SECTION 4 — CONTRACT TERMS

Payment terms: Net 45
IP ownership: All deliverables owned by Client upon full payment
Liability cap: 6 months of fees paid under the applicable SOW
Dispute resolution: Mediation first, then binding arbitration

SECTION 5 — MARKET COMPARISON (2024 RFQ)

Vendor X (Big 4): Blended rate approximately $285/hour
Vendor Y (Boutique): Blended rate approximately $190/hour
Gamma (incumbent): Blended rate approximately $194/hour

CR-2024-047 has not been approved and should not be actioned until
written sign-off from the Client Programme Director is obtained.
```

## mock-data/gamma/po.txt

```
PURCHASE ORDER — PROFESSIONAL SERVICES
PO Number:    PO-2024-GAM-00392
Issue Date:   April 5, 2024
Buyer:        Acme Corp — ERP Programme Office
Supplier:     Gamma Consulting Group, Vendor Code: GAMMA-007

LINE ITEMS — MARCH 2024 (SOW-2024-07)

Line  Role                    Hours   Rate/hr   Line Total
001   Principal Consultant      160   $245.00   $39,200.00
002   Senior Consultant         280   $195.00   $54,600.00
003   Associate Consultant      240   $135.00   $32,400.00
004   Project Manager           120   $225.00   $27,000.00
005   Training Specialist       120   $150.00   $18,000.00
006   Travel & Expenses           –       –      $7,200.00

                                   Total: $178,400.00

REFERENCE: BASELINE PERIOD

PO-2022-GAM-00104 (Q2 2022):
  Total hours: 480/month
  Monthly total: $69,600.00

PROCUREMENT NOTES

Budget owner:  James Okafor, ERP Programme Director
Approved scope: SAP S/4 Logistics + Finance go-live (Phase 2)
Budget note:   Monthly spend above Phase 2 allocation.
               CFO sign-off required for CR-2024-047 before additional
               training workstream can be engaged.
```

## mock-data/gamma/ola.txt

```
SERVICE LEVEL AGREEMENT — PROFESSIONAL SERVICES
Agreement Reference: PSA-SLA-GAMMA-2024
Provider: Gamma Consulting Group  |  Client: Acme Corp

SECTION A — DELIVERY COMMITMENTS

A1. Deliverables
    Reviewed by Principal Consultant before submission.
    Client acceptance period: 10 business days.
    Rework cycles: up to 2 revisions included.
    Third revision onwards billed at standard rates.

A2. Resources
    Named resources guaranteed for SOW duration.
    Substitution: 15-day advance notice required.
    Client approval required for Principal-level substitutions.

A3. Milestones
    Phase 2 go-live target: June 30, 2024
    Delay penalty: 2% per week on final invoice (Consultant-caused delay)

SECTION B — RESPONSE & ESCALATION

B1. Communication
    Email response:    4 business hours
    P1 escalation:     1 hour to Programme Director
    P2 escalation:     4 hours to Senior Manager
    Status reports:    Weekly, Monday by 10:00 AM

SECTION C — PERFORMANCE

C1. KPIs
    On-time deliverable rate: 90% target
    Milestone achievement:    85% within original date
    NPS:                      Minimum 7.5/10

C2. Penalties / Incentives
    Below 80% on-time: 5% invoice reduction
    Milestone delay (Consultant-caused): 2%/week, max 10%
    Above 95% + NPS > 9.0: 3% bonus on final milestone

SECTION D — CHANGE CONTROL

Scope expansion beyond the active SOW requires a signed Change Request
approved by the Client Programme Director.
For incremental values above $50,000, CFO approval is also required.
Consultant shall not commence work under an unapproved Change Request.

Engagement model: Time-and-materials, unchanged since 2022.
```

## mock-data/delta/contract.txt

```
HARDWARE SUPPLY AGREEMENT
Parties: Acme Corp ("Buyer") and Delta Hardware Inc ("Supplier")
Contract: HSA-DELTA-2021  |  Renewal: HSA-DELTA-2024
Term: January 2024 – December 2026

SECTION 1 — PRODUCTS & SCOPE

Delta Hardware Inc supplies server hardware, networking equipment, and
rack infrastructure for the Acme Corp data centre ERP migration.

SECTION 2 — PRICING

2021 Baseline Unit Prices:
  1U Compute Server (16c/128GB):   $4,200.00/unit
  2U Storage Server (48-bay):      $8,800.00/unit
  25GbE Top-of-Rack Switch:        $3,600.00/unit
  42U Rack (power + cooling):      $2,100.00/unit
  3-Year Hardware Support/unit:    $420.00/unit/year

2024 Renewal Unit Prices:
  1U Compute Server (16c/128GB):   $4,620.00/unit
  2U Storage Server (48-bay):      $9,240.00/unit
  25GbE Top-of-Rack Switch:        $3,780.00/unit
  42U Rack (power + cooling):      $2,205.00/unit
  3-Year Hardware Support/unit:    $462.00/unit/year

CPI for period January 2021 – January 2024: 8.4%
Price protection: Rates locked for 24 months from January 2024.

SECTION 3 — PROCUREMENT VOLUMES

2021 Baseline (full year):
  Total units: 50

2024 Current (YTD through Q1):
  Compute servers:  38 units
  Storage servers:  18 units
  Network switches: 20 units
  Racks:            12 units
  Total units:      88

Note: 2024 volume driven by DC2-BUILD-2024 capital project (one-time).
Post-migration volumes expected to return to 2021 baseline levels.

SECTION 4 — TERMS

Payment: Net 60 on delivery
Warranty: 3-year RTB on all units
Volume discount tiers: 50-99 units 3%, 100-249 units 6%, 250+ units 9%

SECTION 5 — COMMERCIAL MODEL

Perpetual hardware ownership. No subscription or consumption-based pricing.
Support renewal optional at each 3-year term. Model unchanged from 2021.
```

## mock-data/delta/po.txt

```
PURCHASE ORDER — HARDWARE PROCUREMENT
PO Number:    PO-2024-DEL-00156
Issue Date:   February 12, 2024
Buyer:        Acme Corp — IT Infrastructure, Data Centre Build Programme
Supplier:     Delta Hardware Inc, Vendor ID: DHI-ACME-0031

LINE ITEMS

Line  Part Number     Description                     Qty    Unit Price    Line Total
001   DHI-1U-16C128   1U Compute Server (16c/128GB)    38    $4,620.00     $175,560.00
002   DHI-2U-48B      2U Storage Server (48-bay)       18    $9,240.00     $166,320.00
003   DHI-SW-25G      25GbE Top-of-Rack Switch         20    $3,780.00     $75,600.00
004   DHI-RACK-42U    42U Rack with PDU + cooling      12    $2,205.00     $26,460.00
005   DHI-SUPP-3Y     3-Year Hardware Support          88    $462.00/yr    $40,656.00
006   DHI-INSTALL     On-site racking & cabling         1    $8,500.00     $8,500.00

                          Subtotal: $493,096.00
                          Volume discount (9%): -$44,379.00
                          Net Total: $448,717.00

REFERENCE: BASELINE PURCHASE

PO-2021-DEL-00041 (full year 2021):
  Total units: 50
  Total spend: $168,200.00

PROCUREMENT NOTES

Capital project: DC2-BUILD-2024 (one-time, not recurring opex)
Budget code:    CAPEX-INFRA-2024-DC2
Approval:       Board approved (exceeds $250,000 CAPEX threshold)
Finance note:   Volume increase is project-driven. Steady-state procurement
                expected to normalise post data centre commissioning (Q3 2024).
```

## mock-data/delta/ola.txt

```
HARDWARE WARRANTY & SUPPORT AGREEMENT
Reference: HWSA-DELTA-ACME-2024  |  Term: 3 years from delivery
Provider: Delta Hardware Inc  |  Customer: Acme Corp

SECTION A — WARRANTY

A1. Standard Coverage
    3-year return-to-base (RTB) warranty on all units
    DOA: 30-day advance replacement (next business day)
    Accidental damage: Not covered

A2. Exclusions
    Physical damage, liquid ingress, power surge outside specifications
    Unauthorised modifications
    Components past published end-of-life date

SECTION B — SUPPORT RESPONSE TIMES

Issue Type                   Response         Resolution Target
Hardware failure (P1)        4 business hours Parts shipped within 2 business days
Performance degradation (P2) 8 business hours 5 business days
Configuration query (P3)     1 business day   5 business days
General enquiry (P4)         2 business days  As required

SECTION C — RECOVERY

DOA replacement dispatch:  Next business day
Parts delivery:            2 business days
On-site (if contracted):   4-hour response

Spare parts held for minimum 5 years post end-of-sale.
Customer may purchase strategic spares at 10% discount.

SECTION D — COMMERCIAL MODEL

Perpetual hardware ownership. No subscription or consumption-based pricing.
Support is optional and renewable at 3-year intervals.
On-site premium support upgrade available at $180/unit/year.
```

---

## Setup Instructions

After creating all files, run these commands in order:

**1. Set up the Python backend:**
```bash
cd contract-gap-analyzer/backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**2. Add your Anthropic API key to backend/.env:**
```
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here
```
Get your key from https://console.anthropic.com

**3. Set up the React frontend:**
```bash
cd ../frontend
npm install
```

**4. Start the backend (Terminal 1):**
```bash
cd contract-gap-analyzer/backend
source .venv/bin/activate
python3 app.py
```
You should see: `Running on http://127.0.0.1:5001`

**5. Start the frontend (Terminal 2):**
```bash
cd contract-gap-analyzer/frontend
npm run dev
```
You should see: `Local: http://localhost:5173`

**6. Open http://localhost:5173 in your browser.**

**7. Test with mock data:**
- Select any vendor from the dropdown
- Click the 📄 Contract slot and upload `mock-data/alpha/contract.txt`
- Click the 🧾 Purchase Order slot and upload `mock-data/alpha/po.txt`
- Click the 📋 OLA/SLA slot and upload `mock-data/alpha/ola.txt`
- Click **Run Gap Analysis**

The system also accepts real `.docx` and `.pdf` contract documents.
Without an API key the tool still runs in mock mode using vendor baseline profiles.

**Prerequisites:** Python 3.11+, Node.js 18+, npm
**macOS note:** Port 5000 is used by AirPlay — the backend runs on port 5001 intentionally.
