# Solution Design: Contract Admin AI

This note describes the **current** prototype in this repository. Earlier drafts of the design explored Docling, a local Llama model, SQLite audit storage, and production-scale savings claims. Those items are not part of the current public implementation.

## Why this exists

Contract administrators compare contractor Daily Work Reports with inspector records before payment-sensitive quantities can be accepted. The records arrive as PDFs. The comparison is slow, easy to mistype, and hard to reconstruct later.

The product job is:

```text
messy PDF records -> structured data -> deterministic checks -> exception queue -> human review
```

## Current architecture

| Layer | Current implementation | What it does |
|---|---|---|
| 1. Ingest | PyMuPDF | Extract plain text from each PDF |
| 2. Extract | Claude Haiku via Anthropic tool use | Fill a Pydantic `DWRReport` schema |
| 3. Validate | Pydantic V2 | Reject unusable extraction output |
| 4. Reconcile | Pure Python | Compare quantities with a ±5% rule |
| 5. Review | JSON / portfolio tables | Show MATCH, FLAG, NEW, MISSING with source values |

The FastAPI app in `api/` runs this path for uploaded PDFs. The standalone demo in `demo/` skips PDF extraction and reconciles synthetic markdown fixtures so the comparison logic can be inspected without an API key.

## Design decisions

### AI extracts; Python calculates

The model is used to turn inconsistent document text into structured fields. Variance percentages and status labels are calculated in Python. The same structured inputs produce the same comparison output.

### Human review stays in the loop

FLAG, NEW, and MISSING items are review items. The prototype does not approve payment or close a discrepancy automatically.

### Docling was dropped

Docling was tested for table preservation. The current code uses PyMuPDF only. Layout variation is handled at extraction time from plain text.

### Local LLM was a prototype, not the current API

`demo/extract.py` still contains the earlier Ollama / Llama 3.2 path, including optional SQLite writes for that prototype. The public API path uses Claude Haiku and does not persist results.

### No persistent audit database in the current API

The API returns a review-ready report and deletes temporary PDFs after the request. Storing human review decisions is future work, not a current feature.

## What the fixtures show

The public demo fixtures contain 22 line items across CO-21, CO-56, and CO-99:

- 17 MATCH
- 3 FLAG
- 2 NEW
- 0 MISSING

CO-99 is synthetic and includes Foreman +25.0%, dump truck +33.3%, granular +15.6%, plus NEW Flagperson and pickup items.

## Limitations

- Extraction accuracy has not been published as a measured benchmark. See `docs/evals.md`.
- The API is not publicly deployed.
- Heavily degraded PDFs may still need manual fallback.
- There is no production pilot result in this repository.

## Transfer

The same loop applies to other operations workflows: purchase orders vs invoices, work instructions vs execution evidence, and calibration records vs review dates. OpsTrace in `ops_trace_proof_bundle/` is the static transfer demonstration.
