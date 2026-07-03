# DocDock Knowledge Assistant Project Plan

## Objective

Build one production-style, keyless application that answers questions from synthetic clinic
documents, cites retrieved evidence, refuses weak or risky requests, records safe traces,
evaluates deterministic quality, and creates internal human handoffs.

## Required MVP Status

| Capability | Status | Evidence |
|---|---|---|
| App shell | Implemented | React/Vite workspace |
| Synthetic corpus | Implemented | Manifest plus seven labeled fixtures |
| Local upload/extraction | Implemented | UTF-8 Markdown/text validation tests |
| Chunking | Implemented | Section-aware deterministic chunk tests |
| Local embeddings | Implemented | Versioned hashing-provider tests |
| Retrieval | Implemented | Dense, BM25, hybrid, rerank APIs and evals |
| Cited answers | Implemented | Inline/retrieved citation integration test |
| Exact fallback | Implemented | API contract and golden cases |
| Prompt-injection resistance | Implemented | Deterministic classifier and eval metric |
| Redacted traces | Implemented | API privacy integration tests |
| Keyless eval runner | Implemented | Mini and golden CLI gates |
| CI | Implemented | Backend, frontend, eval, drift, verifier jobs |
| Technical README | Implemented | Local setup, checks, limitations, disclaimer |

## Safe Strong-Version Additions

- Controlled seven-tool registry
- Tool-call audit records
- Human handoff state machine and API
- React handoff review workspace
- Local cost and latency estimates
- Optional PostgreSQL/pgvector, Langfuse, and OpenTelemetry adapters

## Deferred Work

- Hosted deployment
- Production authentication and role enforcement
- Durable handoff/tool persistence
- OCR/scanned PDF support
- Browser automation tests
- External model and prompt comparisons

These remain deferred because they do not improve the core keyless RAG/eval/fallback proof enough
to justify their implementation and operational risk in the MVP.

## Execution Rules

All further work follows `docs/CODING_AGENT_PROTOCOL.md`: small tickets, meaningful tests, honest
failure logging, no unrun-test claims, and no remote push or deployment without explicit approval.
