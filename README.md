# Contract Admin AI + OpsTrace

AI-assisted workflow system for turning messy operational records into structured data, deterministic checks, exception queues, human review, and dashboard visibility.

The source case is construction contract administration: comparing contractor Daily Work Reports against inspector records for payment-sensitive discrepancies. The broader product thesis is **OpsTrace**: the same pattern applied to procurement, manufacturing, AIT, logistics, and other operations-heavy workflows where records, evidence, and decisions are scattered.

Core principle:

> AI assists. Deterministic logic validates. Humans approve risky exceptions.

**Live portfolio page:** [https://nami3777.github.io/contract_admin_AI/](https://nami3777.github.io/contract_admin_AI/)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green.svg)](https://fastapi.tiangolo.com/)
[![Pydantic V2](https://img.shields.io/badge/pydantic-v2-green.svg)](https://docs.pydantic.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## Why I built this

I built Contract Admin AI because high-value operational decisions were trapped in PDFs, field records, spreadsheet comparison, and delayed manual reconciliation.

The first product proved a practical loop:

```text
PDF records -> AI structured extraction -> Pydantic schema -> deterministic reconciliation -> exception report -> human review
```

OpsTrace expands that loop into an operations traceability layer:

```text
messy records -> document register -> evidence links -> deterministic checks -> exception queue -> dashboard visibility
```

This is relevant to Robotics/AI Operations, Data Operations, and TPM work: supplier records, purchase orders, invoices, contracts, materials, work instructions, quality records, and delivery evidence create value only when they can be linked, checked, explained, and reviewed.

The goal of this repository is a clear, working operations workflow. The interesting part is the control design: extraction can be probabilistic, variance math stays deterministic, and a person still owns payment-sensitive exceptions.

## OpsTrace Proof Bundle

[![OpsTrace dashboard - overview](ops_trace_proof_bundle/assets/opstrace_hero.png)](ops_trace_proof_bundle/ops_trace_dashboard.html)

**OpsTrace is the transfer layer.** Construction is the source case; operations traceability is the product category.

What it demonstrates:

- document registers for messy operational records
- evidence links between records, not just inside one document
- deterministic exception checks for variance, missing closure evidence, and expired or invalid records
- human-review queues with source records and rule explanations attached
- BI-style visibility into blocked work packages, clean chains, and review status
- manufacturing / AIT transfer map for production travelers, work instructions, calibration records, engineering changes, and nonconformance events

Run the static dashboard locally:

```bash
cd ops_trace_proof_bundle
python tools/validate_ops_trace.py
# then open ops_trace_dashboard.html
```

[Open the OpsTrace proof bundle](ops_trace_proof_bundle/) for the dashboard, fixture data, validation script, and proof notes.

## Procurement / Manufacturing Transfer

| Contract Admin AI / OpsTrace | Procurement / Manufacturing Equivalent |
|---|---|
| Contractor vs inspector DWR discrepancy | PO / invoice / supplier record mismatch |
| Work package | Supplier / material / contract object |
| Quantity variance threshold | Price, delivery, volume, or material anomaly rule |
| Instruction without closure evidence | Work instruction or change order without execution proof |
| Expired certificate / calibration record | Quality, compliance, or supplier qualification issue |
| Exception queue | Savings, risk, or review-opportunity queue |
| Reconciliation report with source values | Explainable procurement decision history |

## Builder Decisions That Matter

- **AI extracts; deterministic logic validates.** Payment-sensitive variance checks are reproducible.
- **Humans approve risky exceptions.** The system prepares the decision; it does not auto-approve payment, compliance, or risk closure.
- **Workflow time is the success metric.** Users care about review-ready output, not model latency alone.
- **Constraints shaped the product.** Real documents are inconsistent, commercial data is sensitive, and ambiguous discrepancies need review context.

## Repo Guide

| Where to start | What you'll find |
|---|---|
| This README | Problem, decisions, architecture, how to run |
| [`ops_trace_proof_bundle/`](https://github.com/Nami3777/contract_admin_AI/tree/main/ops_trace_proof_bundle) | OpsTrace dashboard, screenshots, fixture data, deterministic validation, manufacturing/AIT transfer |
| [`case_study/`](https://github.com/Nami3777/contract_admin_AI/tree/main/case_study) | PDF case study + screenshot |
| [`api/`](https://github.com/Nami3777/contract_admin_AI/tree/main/api) | FastAPI app — ingestion, extraction, reconciliation |
| [`demo/`](https://github.com/Nami3777/contract_admin_AI/tree/main/demo) | Standalone demo scripts, mock data generator, and pipeline tests |
| [`frontend/`](https://github.com/Nami3777/contract_admin_AI/tree/main/frontend) | Portfolio page with demo video and fixture reconciliation tables |
| [`docs/`](https://github.com/Nami3777/contract_admin_AI/tree/main/docs) | Eval plan, security notes, solution design, user research, governance notes |
| [`config/`](https://github.com/Nami3777/contract_admin_AI/tree/main/config) | requirements.txt, .env.example, Procfile |

GitHub Pages serves the portfolio from `/frontend/`. Folder URLs such as `/api/` are not published as Pages directories, so the live page links to the GitHub repository.

---

## Project Context

| Item | Details |
|---|---|
| Role | Solo product builder, business analyst, and AI implementation lead |
| Domain | Contract reconciliation source case; operations traceability transfer layer |
| Users | Contract Administrators, Project Managers, Field Inspectors |
| Timeline | Independent build |
| Scope | User research, workflow mapping, requirements, PDF ingestion, LLM extraction, deterministic reconciliation, REST API, portfolio UI, OpsTrace dashboard |
| Tools | Python, FastAPI, PyMuPDF, Pydantic V2, Claude Haiku (Anthropic API) |
| Constraint | Sensitive construction documents, inconsistent PDF layouts, auditability requirements, no production deployment |
| Status | Prototype; not production-deployed |

---

## Problem

Construction contract administrators spend significant time reconciling contractor Daily Work Reports against inspector records, especially for change-order work where payment depends on accurate quantity validation.

The problem is not only document extraction. The real workflow problem is delayed verification: by the time discrepancies are found, crews may have moved, memories fade, and payment disputes become harder to resolve.

From field observation and user research, the highest-value target was change-order reconciliation because it combines high manual effort, high payment sensitivity, and strong review requirements.

Ontario MTO Time & Materials work uses a ±5% variance threshold and needs a reviewable record of what was compared. Manual processes miss discrepancies and make that review harder to reconstruct later.

---

## Product Decisions

### 1. Cloud LLM vs. local LLM

I initially prototyped with Ollama/Llama 3.2 locally for privacy. The constraint was accuracy: local models struggled with the inconsistent table structures in real DWR PDFs. I switched to Claude Haiku via the Anthropic API. Privacy in the current API is handled by a no-persistence request path: uploaded PDFs are written to a temporary directory, processed, and deleted after each request. Nothing is stored in a database.

### 2. AI reconciliation vs. deterministic reconciliation

I considered letting the LLM both extract and compare quantities. I rejected that approach because financial reconciliation must be reproducible. The final design uses AI for unstructured-to-structured extraction, then deterministic Python logic for variance calculation and status labels. Same inputs always produce the same output.

### 3. Full automation vs. human review

I considered a fully automated approval flow. The constraint was compliance risk: ambiguous quantities, date mismatches, and missing line items still need human judgment. The system returns flagged discrepancies to the contract administrator for review, not an automated decision.

### 4. Direct PDF parsing

I tested Docling for preserving table structures but dropped it — accuracy gains did not justify the dependency and setup overhead. The current implementation uses PyMuPDF exclusively. Real construction PDFs vary in format and quality; the Claude extraction prompt handles layout inconsistencies at the text level rather than the parsing level.

### 5. Technical latency vs. workflow time as success metric

I considered using per-call LLM latency as the primary metric. I chose end-to-end workflow time instead because the user does not care how fast one API call runs; they care how long the full reconciliation process takes from document intake to review-ready output.

---

## What I Built

![Portfolio reconciliation workspace](assets/screenshot.png)

The screenshot above is the portfolio workspace. The live page is [`frontend/index.html`](frontend/index.html). Fixture tables on that page match the standalone demo output.

Four-stage pipeline:

```
PDF pair
  │
  ▼
01-ingest      PyMuPDF extracts plain text, page by page
  │
  ▼
02-extract     Claude Haiku via tool_use → DWRReport (Pydantic V2)
  │              Two reports run concurrently with asyncio.gather
  ▼
03-reconcile   Pure Python: name matching, ±5% variance, MATCH/FLAG/NEW/MISSING
  │
  ▼
04-report      JSON response with source values, variance, and review status
```

**Rule: AI extracts, Python calculates.** The LLM never touches financial math. Variance logic is deterministic.

A no-API-key path also exists: `demo/generate_mock_dwr.py` writes synthetic markdown DWR pairs, and `demo/reconcile.py` compares them with the same MATCH / FLAG / NEW / MISSING labels.

---

## Results

These figures describe the current prototype and its fixtures. They are not production measurements.

| Metric | Result |
|---|---|
| Standalone demo fixtures | 3 DWR pairs, 22 line items: 17 MATCH, 3 FLAG, 2 NEW, 0 MISSING |
| Deterministic reconciliation tests | Covered by `demo/test_pipeline.py` and `tests/test_reconcile.py` |
| Extraction accuracy | Not published as a measured benchmark. [`docs/evals.md`](docs/evals.md) is an evaluation plan, not a scored result set |
| User research | Field observation as a junior inspector, plus conversations with project staff; see [`docs/User_Research.md`](docs/User_Research.md) |
| Deployment status | Prototype; API is not publicly deployed |
| Privacy | API PDFs are processed from a temporary directory and deleted after each request |
| Audit trail | Current API returns a review-ready report. Persistent storage of human review decisions is future work |

Observed manual baseline from field work: reconciling a DWR pair commonly took hours, not minutes, because extraction, comparison, and follow-up were separate manual steps. The prototype target is a review-ready exception report from one pipeline run.

---

## Constraints

- Construction PDFs vary by format, quality, table layout, and naming convention.
- Contract and payment documents contain sensitive commercial data.
- Financial reconciliation requires deterministic calculations and a reviewable output.
- Human review remains necessary for ambiguous items.
- The API is built but not deployed, to avoid ongoing Claude API charges. Local setup runs the full pipeline.

---

## Architecture

```
contract_admin_AI/
├── index.html           GitHub Pages redirect from / to ./frontend/
├── api/
│   ├── main.py          FastAPI app — file validation, temp file lifecycle
│   ├── pipeline.py      Orchestrates ingest → extract → reconcile → response
│   └── extractor.py     Claude Haiku via tool_use → DWRReport (Pydantic V2)
├── demo/
│   ├── schemas.py       Pydantic V2 models (DWRReport, LabourLineItem, ...)
│   ├── generate_mock_dwr.py  Mock DWR pair generator for local testing
│   ├── reconcile.py     Standalone deterministic reconciliation
│   ├── test_pipeline.py Integration checks for the mock demo path
│   ├── ingest.py        Optional PyMuPDF PDF-to-text helper
│   ├── extract.py       Earlier local Ollama/Llama 3.2 prototype
│   └── view_findings.py Optional SQLite viewer for the local prototype
├── frontend/
│   └── index.html       Portfolio page, demo video, fixture tables
├── case_study/
│   ├── README.md
│   ├── ContractAdminAIProductCaseStudy_2026-05-21.pdf
│   └── contractAI_20260522.png
├── docs/
│   ├── evals.md         Evaluation plan, not measured benchmark results
│   ├── security_audit.md
│   ├── Solution_Design.md
│   ├── User_Research.md
│   ├── AI_Governance.md
│   └── builder_stack.md
├── tests/
│   ├── test_reconcile.py
│   └── test_api.py
├── assets/
│   └── screenshot.png
├── config/
│   ├── requirements.txt
│   ├── .env.example
│   └── Procfile
├── ops_trace_proof_bundle/
│   ├── ops_trace_dashboard.html
│   ├── assets/
│   ├── data/
│   ├── tools/
│   └── docs/
├── render.yaml
└── LICENSE
```

`demo/extract.py` and `demo/view_findings.py` belong to the earlier local prototype. They can write a SQLite file during that prototype path. The current FastAPI pipeline does not use SQLite.

---

## How to Run

### Standalone demo (no API key)

```bash
git clone https://github.com/Nami3777/contract_admin_AI.git
cd contract_admin_AI
pip install -r config/requirements.txt

python demo/generate_mock_dwr.py
python demo/reconcile.py
python demo/test_pipeline.py
pytest
```

Expected fixture totals: 22 line items, 17 MATCH, 3 FLAG, 2 NEW. CO-99 is the synthetic discrepancy pair: Foreman +25.0%, dump truck +33.3%, granular +15.6%, plus NEW Flagperson and pickup items.

### API pipeline

```bash
cp config/.env.example .env
# edit .env and set ANTHROPIC_API_KEY

uvicorn api.main:app --reload
```

Open `http://localhost:8000` for the portfolio page. Live PDF upload is available through the API, not through the static GitHub Pages site.

### API

**`POST /api/reconcile`** — Upload two DWR PDFs; receive a structured reconciliation report.

```bash
curl -X POST http://localhost:8000/api/reconcile \
  -F "ca_pdf=@ca_report.pdf" \
  -F "contractor_pdf=@contractor_report.pdf"
```

**Response:**
```json
{
  "work_date": "05-Aug-21",
  "change_order": "CO-21",
  "processing_time_seconds": 11.4,
  "summary": { "total": 7, "matches": 7, "flags": 0, "new": 0, "missing": 0 },
  "items": [
    {
      "category": "Labour",
      "description": "Foreman",
      "ca_value": 2.0,
      "contractor_value": 2.0,
      "variance_pct": 0.0,
      "status": "MATCH"
    }
  ]
}
```

The sample above matches the CO-21 fixture, where every comparable line is identical. Constraints: max 5 MB per file, PDF only. Claude extraction needs `ANTHROPIC_API_KEY`.

---

## Validation and Limitations

I validated the problem through field experience, analysis of DWR reconciliation patterns, and user research notes in [`docs/User_Research.md`](docs/User_Research.md). The current prototype is tested against synthetic and anonymized DWR-style fixtures.

This is not production usage validation. The next validation step would be a controlled pilot using anonymized project documents and measuring upload-to-review completion time, discrepancy review rate, and user trust.

Current limitations:
- [`docs/evals.md`](docs/evals.md) defines how extraction and reconciliation should be measured. It does not report a completed 95% extraction-accuracy benchmark.
- The API is not deployed; the portfolio page shows a demo video and fixture tables.
- The current API has no persistent audit trail; review decisions are not stored.
- Edge cases in heavily degraded or non-standard PDF layouts may require manual fallback.
- `demo/extract.py` still documents the earlier Ollama path and is not required to run the public demo.

---

## Next Iteration

- Persistent audit trail for human review decisions alongside extraction results
- Batch processing for full-project reconciliation runs
- Confidence scoring per extracted line item
- Controlled pilot with anonymized documents from a real project
- Measured extraction evals against the fixture plan in `docs/evals.md`

---

## Compliance Design

- **Human review remains in the loop:** FLAG, NEW, and MISSING items are review items, not automatic approvals
- **Deterministic ±5% variance rule** on comparable quantities
- **No user data retained by the API:** temp files are deleted by a `TemporaryDirectory` context manager on success and error

---

## License

MIT — see [LICENSE](LICENSE).

All test data is synthetically generated or anonymized. Provided as-is for portfolio demonstration.

---

*Model: claude-haiku-4-5-20251001 | Stack: FastAPI · PyMuPDF · Pydantic V2 · Anthropic SDK*
