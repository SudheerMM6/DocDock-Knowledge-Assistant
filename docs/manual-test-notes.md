# Manual Test Notes

## Chat
- Normal questions return cited answers.
- Missing-policy questions return: "I don’t know based on the available support documents."
- Escalation routes include a ticket ID.
- `force_no_key_mode=true` forces deterministic extractive generation even when an LLM key is configured.

## Search
- Every result includes `dense_score`, `bm25_score`, `rrf_score`, `rerank_score`, and `final_rank`.
- Search filters apply to source metadata.

## Privacy
- Logs and traces should contain redacted user text by default.
- Raw user text should appear only when raw trace capture is explicitly enabled.

## Evaluation
- `POST /api/eval/run` stores an eval result.
- `GET /api/eval/latest` returns the latest result without rerunning evaluation.
- `POST /api/eval/compare-retrievers` returns all four retrieval strategies.
- Eval uses a deterministic judge in no-key mode and can use an LLM judge when an API key and model are configured.
- Full golden eval can be run with `python -m app.cli eval --dataset golden --min-faithfulness 0.8`.
- Drift thresholds can be checked with `python -m app.cli drift-check --dataset golden`.
- Dependency-light verification can be run with `python scripts/verify_project.py`.
- CI includes a weekly scheduled drift run and a manual dispatch trigger.

## Metrics
- `GET /api/metrics` returns JSON metrics for dashboards.
- `GET /api/metrics/prometheus` returns text exposition metrics.

## Database Mode
- Local no-key demo mode works with `USE_DATABASE=false`.
- Docker Compose sets `USE_DATABASE=true`, starts PostgreSQL/pgvector, runs Alembic migrations, then starts the API.
- In database mode, documents, chunks, tickets, feedback, eval runs, trace events, chat messages, and prompt versions are persisted.

## Observability
- Langfuse mirroring is optional and only activates when credentials are present.
- Trace payloads use redacted text by default.
- Chat traces include prompt versions, estimated token counts, and estimated cost.
- HTTP responses include an `x-trace-id` header when served through FastAPI.
- `GET /api/traces` lists recent local traces for dashboard inspection.
