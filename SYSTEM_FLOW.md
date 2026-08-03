# Contract Gap Analyzer — System Flow

A step-by-step walkthrough of every stage from the moment a user clicks
**Run Gap Analysis** to the moment the negotiation battlecard appears on screen.

---

## Architecture Overview

```
┌─────────────────────────────────┐        ┌───────────────────────────────────┐
│         BROWSER (React 19)      │        │       FLASK API  (Python 3.14)    │
│                                 │        │                                   │
│  AuditControlPanel              │        │  POST /api/audit                  │
│  SystemConsole (log polling)    │◄──────►│  GET  /api/logs                   │
│  KpiRibbon                      │        │  GET  /api/vendors                │
│  ProcessingStats                │        │  GET  /api/config                 │
│  NegotiationBattlecard          │        │                                   │
└─────────────────────────────────┘        └──────────────┬────────────────────┘
         Vite dev proxy :5173                              │
         /api → localhost:5001                             │
                                               ┌───────────▼──────────┐
                                               │   Claude AI (LLM)    │
                                               │   claude-sonnet-4-6  │
                                               │   Anthropic API      │
                                               └──────────────────────┘
```

**Single source of truth:** `backend/risk_config.json`
All parameters, thresholds, weights, classifier settings, and LLM prompts
are read from this file on every request. No application restart is needed
to change risk rules.

---

## Step 1 — Page Load: Vendor List and Config

**File:** `frontend/src/components/AuditControlPanel.jsx`

When the browser loads, `AuditControlPanel` fires a `GET /api/vendors` request.

**Backend handler** (`app.py → get_vendors()`):
1. Calls `load_config()` — reads `risk_config.json` fresh from disk.
2. Extracts the `vendor_profiles.profiles` array.
3. Returns `[{ id, name, category }, ...]` as JSON.

The dropdown is populated dynamically. Adding a vendor to `risk_config.json`
makes it appear in the UI immediately with no code change.

---

## Step 2 — User Selects Vendor and Uploads Documents

**File:** `frontend/src/components/AuditControlPanel.jsx`

The user:
1. Picks a vendor from the dropdown (e.g. *Alpha Systems Ltd*).
2. Optionally uploads up to three files — **Contract**, **Purchase Order**, **OLA/SLA**.

Accepted formats: `.docx`, `.pdf`, `.txt`

The file inputs use `accept=".txt,.pdf,.doc,.docx,.md"`. The hint text on
each slot shows `.docx · .pdf · .txt` so the user knows what to drop in.

When **Run Gap Analysis** is clicked, `handleSubmit()` builds a `FormData`
object containing `vendor_id` plus any uploaded files, then POSTs it to
`/api/audit`.

---

## Step 3 — Request Arrives at Flask

**File:** `backend/app.py → run_audit()`

The request enters `run_audit()`. The first thing that happens:

```python
config = load_config()        # risk_config.json re-read from disk
run_id = datetime.now(...).strftime("%Y%m%d_%H%M%S_%f")
start_time = time.time()      # wall-clock timer starts
total_input_tokens  = 0       # token accumulators
total_output_tokens = 0
```

The `run_id` is a timestamp string used to uniquely identify this audit
in the log trail and in the frontend display.

---

## Step 4 — File Parsing (`extract_text_from_file`)

**File:** `backend/app.py → extract_text_from_file()`

For each of the three file slots (`contract`, `po`, `ola`), if a file was
uploaded, the backend routes by file extension:

| Extension | Library | How text is extracted |
|---|---|---|
| `.docx` | `python-docx` | All paragraphs joined by newline; table cells joined by ` \| ` |
| `.pdf` | `pdfminer.six` | `extract_text(BytesIO(raw))` |
| `.txt` / anything else | built-in | `bytes.decode("utf-8", errors="replace")` |

All three documents are then joined into a single string:

```
[CONTRACT]
<contract text>

[PO]
<po text>

[OLA]
<ola text>
```

This `combined_text` is what gets classified and sent to the LLM.
Every log entry is pushed to the in-memory buffer via `push_log()` so the
browser console updates in real time (see Step 10).

---

## Step 5 — Document Classification

**File:** `backend/app.py → classify_document()`

The classifier determines the nature of the document set using
**keyword density** — how frequently SLA-related or commodity-related
terms appear per total word count.

**SLA keywords** (from `risk_config.json`):
`uptime`, `latency`, `availability`, `rto`, `rpo`, `breach`, `outage`,
`remediation`, `escalation`, `service level`, `penalty`, `credit` … (22 total)

**Commodity keywords** (from `risk_config.json`):
`unit price`, `volume`, `sku`, `invoice`, `quantity`, `purchase order`,
`rate card`, `per unit`, `discount`, `net 30`, `net 60` … (21 total)

**Density formula:**
```
sla_density       = total SLA keyword hits / total word count
commodity_density = total commodity keyword hits / total word count
```

**Classification decision tree:**
```
sla_density ≥ 0.025 AND commodity_density ≥ 0.015  →  Hybrid
sla_density ≥ 0.025                                 →  SLA-Focused
commodity_density ≥ 0.020                           →  Commodity-Based
otherwise                                           →  General / Unclassified
```

The resulting label (`Hybrid`, `SLA-Focused`, etc.) is passed to Claude
as context so the LLM knows how to weight its interpretation.

If no documents were uploaded, classification is skipped and `doc_type`
is set to `Mock/Fallback`.

---

## Step 6 — LLM Metric Extraction

**File:** `backend/app.py → extract_metrics_llm()`

This is the first Claude API call.

### 6a — Dynamic Schema Generation

`build_extraction_schema(config)` uses `pydantic.create_model()` to build
a Pydantic model at runtime from `risk_config.json`:

```python
fields = {
    "price_variance_pct":    (Optional[float], None),
    "consumption_delta_pct": (Optional[float], None),
    "sla_breach_risk":       (Optional[float], None),
    "licensing_shift_risk":  (Optional[float], None),
    "confidence":            (Optional[float], None),
    "notes":                 (Optional[str],   None),
}
ContractMetrics = create_model("ContractMetrics", **fields)
```

Adding a parameter to `risk_config.json` automatically adds a new field
to this schema — no code change required.

### 6b — Prompt Construction

The prompt sent to Claude contains:
- The document type label from Step 5
- The vendor name
- The full `combined_text` (truncated to 8,000 characters)
- Per-parameter extraction instructions from `risk_config.json`:
  - e.g. *"Calculate ((new_price − old_price) / old_price) × 100. Return a positive number for increases."*
- The JSON schema the LLM must match exactly

### 6c — Claude API Call

```
Model:       claude-sonnet-4-6
Temperature: 0.1  (low — deterministic extraction)
Max tokens:  2,048
System:      "You are a forensic procurement analyst AI..."
```

Claude reads the raw contract, PO, and OLA text, locates the baseline
values and the current values, performs the calculations itself, and
returns a JSON object.

### 6d — Response Parsing and Validation

The raw response text is searched for a JSON object with a regex
(`re.search(r"\{.*\}", raw, re.DOTALL)`). The JSON is then validated
against the Pydantic model. Any field Claude could not determine is `null`.

Token usage is captured:
```python
usage = {
    "input_tokens":  response.usage.input_tokens,
    "output_tokens": response.usage.output_tokens,
}
total_input_tokens  += usage["input_tokens"]
total_output_tokens += usage["output_tokens"]
```

---

## Step 7 — Baseline Infill

**File:** `backend/app.py → run_audit()` (infill loop)

After extraction, any metric that Claude returned as `null` is filled from
the vendor's `baseline_metrics` in `risk_config.json`:

```python
for param in config["parameters"]:
    if metrics.get(param["key"]) is None:
        metrics[param["key"]] = vendor["baseline_metrics"][param["key"]]
```

This ensures the risk score is always calculable. The `data_source` field
in the response is set to `"uploaded_documents"` when real data was used
and `"mock_profile"` when the baseline was the only source.

---

## Step 8 — Weighted Risk Scoring

**File:** `backend/app.py → calculate_risk_score()`

Each metric is normalised to `[0, 1]` against its thresholds, then
multiplied by its weight. The results are summed and scaled to `0–100`.

**Normalisation formula:**

```
if value ≥ threshold_critical:
    normalized = 1.0

elif value ≥ threshold_warn:
    normalized = 0.5 + 0.5 × (value − warn) / (critical − warn)
    # interpolates from 0.5 → 1.0 through the warn-to-critical band

else:
    normalized = 0.5 × value / warn
    # interpolates from 0 → 0.5 below the warn threshold
```

**Parameters (from `risk_config.json`):**

| Parameter | Weight | Warn | Critical |
|---|---|---|---|
| price_variance_pct | 0.40 | 50% | 200% |
| consumption_delta_pct | 0.25 | 100% | 500% |
| sla_breach_risk | 0.20 | 0.40 | 0.75 |
| licensing_shift_risk | 0.15 | 0.30 | 0.70 |

**Composite score:**
```
score = Σ (weight × normalized) × 100     capped at 100
```

**Severity assignment:**
```
score ≥ 75  →  CRITICAL
score ≥ 50  →  HIGH
score ≥ 25  →  MEDIUM
score  < 25  →  LOW
```

---

## Step 9 — Battlecard Generation

**File:** `backend/app.py → generate_battlecard_llm()`

This is the second Claude API call.

The prompt template is loaded from `risk_config.json → remediation.prompt_template`
and filled with:
- Vendor name
- Composite risk score
- Severity label
- Document type
- All extracted metrics with human-readable labels

Claude is instructed to produce **exactly 3 actionable remediation bullets**
in Markdown format, each citing actual numbers from the metrics, focused
on one of: price caps, SLA penalty clauses, audit rights, or substitution.

```
Model:       claude-sonnet-4-6
Temperature: 0.3  (slightly higher — creative negotiation language)
Max tokens:  1,024
```

Token usage is captured and added to the accumulators.

If the Anthropic API key is absent or the API call fails, `_rule_based_battlecard()`
produces a deterministic fallback using threshold comparisons on the metrics directly.

---

## Step 10 — Cost and Time Calculation

**File:** `backend/app.py → run_audit()` (after both LLM calls)

```python
elapsed  = round(time.time() - start_time, 2)

llm_cost = round(
    (total_input_tokens  / 1_000_000 * 3.00) +   # $3.00 per million input tokens
    (total_output_tokens / 1_000_000 * 15.00),    # $15.00 per million output tokens
    6
)
```

Pricing is for `claude-sonnet-4-6` (confirmed via Anthropic API pricing).

These values are added to the response payload alongside the token breakdown.

---

## Step 11 — Response Assembly and Audit Trail

**File:** `backend/app.py → run_audit()` (result dict)

The final JSON response sent back to the browser:

```json
{
  "run_id":                   "20240616_143022_123456",
  "vendor_id":                "vendor_alpha",
  "vendor_name":              "Alpha Systems Ltd",
  "vendor_category":          "Software & Licensing",
  "doc_type":                 "Hybrid",
  "data_source":              "uploaded_documents",
  "metrics": {
    "price_variance_pct":    216.67,
    "consumption_delta_pct": 583.33,
    "sla_breach_risk":       0.72,
    "licensing_shift_risk":  0.85
  },
  "risk_score":               100.0,
  "severity":                 "CRITICAL",
  "battlecard":               "- **Immediate Price Cap Clause**: ...",
  "parameters":               [ /* full config array for frontend rendering */ ],
  "timestamp":                "2024-06-16T14:30:22Z",
  "processing_time_seconds":  14.82,
  "llm_cost_usd":             0.023400,
  "token_usage": {
    "input_tokens":  1480,
    "output_tokens": 1080,
    "total_tokens":  2560
  }
}
```

The full result plus a 30-entry log snapshot is appended to
`backend/logs/audit_trail.jsonl` as a newline-delimited JSON record —
one line per run, permanently preserved.

---

## Step 12 — Live Log Streaming (SystemConsole)

**File:** `frontend/src/components/SystemConsole.jsx`
**File:** `backend/app.py → get_logs()`

While the audit runs, `SystemConsole` polls `GET /api/logs?since=<cursor>`
every **500 ms**. The cursor is the count of log entries already received.

The backend returns only new entries since the cursor:
```python
new_logs = _log_buffer[since:]
```

This is cursor-based — no duplicate entries are ever sent. The in-memory
buffer holds up to 1,000 entries and is protected by a `threading.Lock`.

Each log entry has a `level` (`INFO`, `WARN`, `ERROR`) which maps to a
colour in the Monokai palette on the frontend.

---

## Step 13 — Frontend Rendering

**Files:** `frontend/src/App.jsx`, `KpiRibbon.jsx`, `ProcessingStats.jsx`,
`NegotiationBattlecard.jsx`

When `onAuditComplete(data)` fires in `App.jsx`, the result flows into
four components:

### KpiRibbon
- Loops over `result.parameters` (the full config array from the backend).
- For each parameter, looks up the value in `result.metrics`.
- Computes `normalized` and `contribution_pts` locally in the browser
  using the same formula as the backend (Step 8).
- Assigns the OK / WARN / CRITICAL badge via threshold comparison.
- Renders a **Score Decomposition** section with:
  - One horizontal bar per parameter showing earned pts vs maximum pts
  - Inline formula: `norm 0.85 × w 0.40 = 34.0 pts / 40 max`
  - A composite total bar coloured by severity with threshold tick marks

### ProcessingStats
- Displays a three-card strip: **Time**, **API Cost**, **Tokens**.
- Hidden entirely if `token_usage.total_tokens === 0` (mock run with no LLM calls).

### NegotiationBattlecard
- Renders the `battlecard` string through `react-markdown`.
- Shows the SVG half-circle risk gauge (0–100) coloured by severity.
- Displays `doc_type` and `data_source` as small metadata chips.

---

## Step 14 — Configuration-Driven Extension

To add a new risk parameter (e.g. `contract_duration_risk`), only
`risk_config.json` needs to change:

```json
{
  "key":                "contract_duration_risk",
  "label":              "Contract Duration Risk",
  "weight":             0.10,
  "threshold_warn":     0.40,
  "threshold_critical": 0.80,
  "unit":               "score",
  "format":             "score",
  "llm_instruction":    "Assess risk from auto-renewal lock-in and notice period asymmetry on a 0–1 scale."
}
```

This single change automatically:
- Adds the field to the Pydantic extraction schema (Step 6a)
- Includes the extraction instruction in the Claude prompt (Step 6b)
- Includes the metric in the risk score calculation (Step 8)
- Adds a new KPI card to the ribbon (Step 13)
- Adds a new bar to the Score Decomposition (Step 13)

No Python, no JSX, no restart required.

---

## Data Flow Summary

```
User uploads .docx / .pdf / .txt
        │
        ▼
extract_text_from_file()          — python-docx / pdfminer / utf-8 decode
        │
        ▼
classify_document()               — keyword density → Hybrid / SLA-Focused / Commodity-Based
        │
        ▼
extract_metrics_llm()             — Claude call 1: reads raw text, calculates deltas
        │
        ▼
Baseline infill                   — null fields filled from risk_config.json vendor profile
        │
        ▼
calculate_risk_score()            — normalize each metric → weight × norm → sum × 100
        │
        ▼
Severity assignment               — ≥75 CRITICAL / ≥50 HIGH / ≥25 MEDIUM / <25 LOW
        │
        ▼
generate_battlecard_llm()         — Claude call 2: 3 actionable remediation bullets
        │
        ▼
Cost & time calculation           — $3.00/M input + $15.00/M output (claude-sonnet-4-6)
        │
        ▼
JSON response + audit_trail.jsonl — permanent append-only record
        │
        ▼
React renders KpiRibbon           — dynamic from parameters[], local score decomposition
        + ProcessingStats          — time / cost / tokens
        + NegotiationBattlecard    — SVG gauge + react-markdown battlecard
```
