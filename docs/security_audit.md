# Security Audit — DWR Reconciliation Platform

**Audit Date:** May 7, 2026, with later consistency updates
**Architecture:** FastAPI backend + Claude API (Anthropic) + static portfolio frontend
**Deployment target:** optional Python host for the API; GitHub Pages for the portfolio page

---

## 1. Data Privacy

**No user data is retained by the current API.**
- Uploaded PDFs are written into a `TemporaryDirectory`, processed, and deleted when the request ends, including error paths.
- The current FastAPI pipeline has no database and does not persist extraction or review decisions.
- The `ANTHROPIC_API_KEY` is never exposed to the frontend or included in any response.

**Synthetic test data only in the repository.**
- All PDF fixtures and sample outputs use anonymized, generated contractor names and non-identifying project numbers.
- No real MTO contract data, real inspector names, or real project locations are committed.

---

## 2. Input Validation

Three layers applied before any file reaches the Claude API:

| Check | Where | Detail |
|-------|-------|--------|
| Required upload fields | FastAPI `UploadFile` | Missing files raise 422 |
| File size limit | `_validate_pdf()` in `main.py` | Max 5 MB per file; returns HTTP 413 |
| PDF magic bytes | `_validate_pdf()` in `main.py` | First 4 bytes must be `%PDF`; returns HTTP 400 |

A malformed or oversized file is rejected before any LLM call is made, protecting both cost and compute.

---

## 3. API Key & Secrets

- `ANTHROPIC_API_KEY` is loaded from the environment. `api/main.py` also reads a local `.env` file through python-dotenv.
- `.env` is gitignored. `.env.example` (committed) contains only the placeholder `sk-ant-your-key-here`.
- The `/health` endpoint returns `{"status": "ok"}` only — no key presence or model info exposed.
- A host such as Render can inject the key at runtime. `render.yaml` expects `ANTHROPIC_API_KEY` to be set in the dashboard, not committed.

---

## 4. Cost Controls

**Per-request cost: ~$0.015 USD** (Haiku pricing: $0.80/M input tokens, $4.00/M output tokens).

Controls that cap runaway spend:
- 5 MB file size limit → limits input token count per call (~4,000–6,000 tokens typical DWR)
- `max_tokens=4096` output cap — sufficient for any DWR, prevents runaway generation
- Two Claude calls per request (CA + Contractor run concurrently via `asyncio.gather`) — concurrent, not sequential, so latency is ~10s not ~20s
- Module-level `AsyncAnthropic` singleton — one connection pool, no per-request setup overhead
- Extraction retries up to 3 times on validation or call failure. That can multiply cost on repeated failures and should be tightened before any public deployment.

**No rate limiting is implemented in the demo.** For production, add a middleware rate limiter (e.g., `slowapi`) keyed on IP.

---

## 5. Error Handling

- All unhandled exceptions in `/api/reconcile` return `HTTP 500` with a generic message: `"Processing failed. Please check your PDFs and try again."`
- Internal stack traces are never forwarded to the caller.
- `HTTPException` re-raised directly so validation errors (400, 413) surface correctly.

---

## 6. CORS Policy

Current setting: `allow_origins=["*"]`.

This is appropriate for a public demo with no authenticated endpoints and no session state. If authentication or user-specific data is added in future, restrict to specific origins.

---

## 7. Design Principles (EU AI Act Alignment)

1. **AI extracts — Python calculates.** Financial variance calculations use pure Python only. The LLM is never trusted for arithmetic.
2. **Structured output via tool use.** Claude is forced to return a typed JSON object matching the `DWRReport` Pydantic schema — no free-text parsing, no hallucinated structure.
3. **Review fields in every response.** Each response includes `processing_time_seconds`, source record IDs, raw CA and contractor values, variance, and status. The model name is fixed in code (`claude-haiku-4-5-20251001`).
4. **Human-verifiable outputs.** Every discrepancy is shown with the raw CA value, raw Contractor value, and calculated variance — nothing is hidden in a black box summary.

---

## 8. Findings Summary

| Area | Status | Note |
|------|--------|------|
| Private data in repo | FIXED | `project.local.md`, `STUDY.md` gitignored; config rewritten |
| API key exposure | CLEAR | Env var only; never in code or response |
| File size / DoS protection | FIXED | 5 MB limit + magic byte check |
| Cost runaway | PARTIAL | max_tokens=4096 and file size cap; extraction may retry up to 3 times |
| Internal error leakage | FIXED | Generic 500 message; no stack traces to caller |
| Temp file cleanup | FIXED | `TemporaryDirectory` deletes request files on success and error |
| Client singleton | FIXED | `AsyncAnthropic` created once at module level |
| Rate limiting | OPEN | Acceptable for demo; add `slowapi` before commercial launch |
| CORS | ACCEPTABLE | `allow_origins=["*"]` safe for unauthenticated public demo |

**Risk Assessment:** Acceptable for a local or unpublished demo. The API is not currently public.
**Open items before any public deployment:** IP-based rate limiting, and tighter retry policy on extraction failures.
