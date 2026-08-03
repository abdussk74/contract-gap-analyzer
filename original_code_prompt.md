You are an expert full-stack developer and enterprise software architect. Implement the "Contract Gap Analyzer" as a fully dynamic, configuration-driven, decoupled web application (React frontend + Flask API backend), optimized for local VS Code debugging.

### 1. Problem Statement & Mission
The "Contract Gap Analyzer" acts as a Forensic Procurement Agent to protect revenue from toxic licensing shifts during ERP migrations. It must flag pricing anomalies (e.g., 200%+ price surges, 500%+ consumption jumps) and generate data-backed contract amendments or product substitutions.

### 2. Configuration-Driven Architecture
- `backend/risk_config.json`: Single source of truth. Include `parameters` (keys, weights, LLM instructions) and `vendor_profiles` (mock data for fallback). NO vendor names should be hardcoded in logic.
- Engine Logic: The backend must use `pydantic.create_model()` to dynamically build extraction schemas at runtime based on `risk_config.json`, ensuring the system scales to new risk parameters without code changes.

### 3. Decoupled Stack & Implementation Strategy
- `backend/app.py`:
  - Endpoints: `/api/vendors`, `/api/config`, `/api/audit`, and `/api/logs` (polling endpoint for streaming console logs).
  - Classifier: Implement a pre-parsing keyword density analysis. If terms like 'uptime', 'latency', or 'remediation' are dense, classify as 'SLA-focused'; otherwise, 'Commodity-Based'. Hybrid documents must attempt to capture both profiles.
  - Persistence: Every run must append the full evaluation state, extracted metrics, and final risk score to `backend/logs/audit_trail.jsonl`.
- `frontend/`: React 19 + Vite + Tailwind CSS.
- Component Architecture:
  - `AuditControlPanel.jsx`: Form for Vendor select and file-picking (Contract/PO/OLA). Handles FormData POST.
  - `SystemConsole.jsx`: Polls `/api/logs` every 500ms to stream backend progress into a Monokai-style terminal.
  - `KpiRibbon.jsx`: Dynamically loops over backend-returned keys to render a responsive KPI grid.
  - `NegotiationBattlecard.jsx`: Markdown-ready container for 3 actionable remediation bullet points.

### 4. Implementation Steps for Claude Code

1. **Initialize Workspace**: Scaffold directories (`backend/`, `frontend/`), init Vite/React, set up Tailwind, and create `.vscode/settings.json` for standardized linting.
2. **Build Configuration Engine & Classifier**: Create `risk_config.json`. Implement the keyword-based classification logic in `app.py` to differentiate between SLA and Commodity structures.
3. **Build Intelligence Core**: Use `pydantic.create_model()` to map schemas from the config file. Ensure the audit cycle appends to `audit_trail.jsonl`. Create a thread-safe global list for logs, served via the `/api/logs` endpoint to prevent blocking the UI.
4. **Assemble React App**: Build the dynamic components. Use `AuditControlPanel.jsx` to bundle `FormData`. Ensure the UI loops over backend-returned metrics to auto-draw the KPI Ribbon.
5. **End-to-End Validation**: Launch the app. Update a weight in `risk_config.json` to verify the backend math and frontend layout adapt instantly. Provide terminal commands to launch the Flask (backend) and Vite (frontend) servers simultaneously.

Please begin by initializing the folder paths and presenting the required package installations.