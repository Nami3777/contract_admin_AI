# AI Governance Notes

**Project:** Contract Admin AI  
**Status:** Prototype governance notes for the current repository

This document describes the control boundary that the current code actually implements, plus the production controls that are still future work.

## Current boundary

> AI assists. Deterministic logic validates. Humans approve risky exceptions.

| Step | Current behavior |
|---|---|
| Extraction | Claude Haiku returns structured DWR fields through tool use |
| Schema check | Pydantic V2 validates types and ranges such as hours between 0 and 24 |
| Comparison | Python calculates variance and assigns MATCH / FLAG / NEW / MISSING |
| Review | FLAG, NEW, and MISSING items remain human-review items |
| Persistence | The current API does not store review decisions |

The earlier local prototype in `demo/extract.py` could write SQLite records. That is not the current FastAPI path.

## What the system does not do

- It does not auto-approve payment or compliance closure.
- It does not publish a measured 95% extraction-accuracy result. `docs/evals.md` is the evaluation plan.
- It does not keep a persistent audit trail of human decisions in the current API.
- It does not claim production certification, SOC 2, or GDPR operational compliance.

## Human-review triggers in the current design

A reviewer should inspect an item when:

- quantity variance exceeds ±5%
- an item is NEW or MISSING
- extraction fails schema validation
- source documents are too degraded to trust

## Privacy in the current API

Uploaded PDFs are processed from a temporary directory and deleted after the request. The API key stays on the server. The public GitHub Pages site does not upload documents.

## Production gaps

A later production version would still need:

- measured extraction evals on anonymized documents
- persistent, access-controlled review history
- rate limiting
- a controlled pilot with real users

Until those exist, this repository should be read as a working prototype with explicit review boundaries.
