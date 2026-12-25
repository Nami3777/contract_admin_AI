# Builder Stack Narrative

This project is a proof bundle for operations, data, and product roles. It shows how I move from workflow pain to a reviewable system: messy records in, structured data and exception queues out.

## Stack in this repository

| Tool | Role In This Project | Product Signal |
|---|---|---|
| Python | Deterministic reconciliation, fixture generation, validation scripts | Payment-sensitive math stays reproducible |
| FastAPI | Local API for PDF upload, extraction, and reconciliation | The workflow can run as a service, not only a notebook |
| PyMuPDF | PDF text extraction | Current ingestion path after Docling was dropped |
| Pydantic V2 | Schema validation at the extraction boundary | Unusable model output is rejected before comparison |
| Claude Haiku | Structured extraction from DWR text | AI is used for messy-to-structured conversion |
| GitHub Pages | Public portfolio page | Reviewers can inspect the product framing and fixture results without setup |
| Static HTML/JS | OpsTrace dashboard | Operations traceability can be inspected without a backend |

An earlier local prototype used Ollama and Llama 3.2. That path remains in `demo/extract.py` and is not required for the public demo.

## Product Judgment

I considered making the workflow fully agentic. I rejected that because contract reconciliation affects payments, compliance, and reviewability.

The product boundary is:

- AI extracts messy document data.
- Deterministic logic calculates financial variance.
- Human reviewers approve exceptions.
- The report shows source values so a reviewer can check the work.

## Operations Transfer

The same stack transfers to other operations workflows:

- procurement mismatches between purchase orders, receipts, and invoices
- manufacturing travelers, work instructions, and calibration records
- exception queues where a person still closes the item

Positioning:

> I use AI and deterministic checks to make operational records reviewable, with a clear boundary between extraction, validation, and human approval.
