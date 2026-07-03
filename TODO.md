# TODO

## Phase 1: Docs, API contracts, architecture, decision records
- [x] Create `AGENTS.md`.
- [x] Create `PLAN.md`.
- [x] Create `TODO.md`.
- [x] Create `README.md`.
- [x] Create `.env.example`.
- [x] Create `.gitignore`.
- [x] Create decision records and experiment docs.

## Phase 2: FastAPI, config, logging, local Postgres/pgvector Docker Compose, Alembic, health, models
- [x] Add backend dependency files.
- [x] Split optional AI/observability dependencies from core local setup.
- [x] Add FastAPI app and routers.
- [x] Add config and structured logging.
- [x] Add Docker Compose for local PostgreSQL + pgvector.
- [x] Add Alembic config and initial migrations.
- [x] Add database models and session file.
- [x] Add optional DB repository persistence for docs, chunks, tickets, feedback, eval runs, traces, messages, and prompt versions.
- [x] Add DB read-back hydration for documents, tickets, feedback, and eval runs.

## Phase 3: Support docs, ingestion, chunking, embeddings, pgvector indexing
- [x] Add sample support documents.
- [x] Add loaders and chunker.
- [x] Add deterministic local embedding baseline.
- [x] Add document upload endpoint.

## Phase 4: Dense retrieval, grounded answer, citations, exact fallback sentence, no-key extractive mode
- [x] Add dense retriever.
- [x] Add citation formatter.
- [x] Add no-key extractive generator.
- [x] Assert exact fallback sentence in tests.
- [x] Apply metadata filters in retrieval.
- [x] Add optional grounded LLM generation path with extractive fallback.

## Phase 5: Golden eval set and eval runner
- [x] Add golden dataset.
- [x] Add deterministic eval metrics.
- [x] Add latest eval endpoint.
- [x] Add CLI eval gate with mini-eval pass threshold.
- [x] Add LLM-as-judge extension with deterministic no-key fallback.
- [x] Pass full golden eval with zero failures in no-key mode.

## Phase 6: Sparse BM25 retrieval, hybrid fusion, reranking, score fields, ablation comparison
- [x] Add `rank_bm25` sparse retriever.
- [x] Add reciprocal-rank fusion.
- [x] Add reranker.
- [x] Add retriever comparison endpoint.
- [x] Add optional CrossEncoder reranker path with lexical fallback.
- [x] Keep retrieval score fields populated after filtering and reranking.

## Phase 7: Intent, urgency, toxicity routing, escalation tickets
- [x] Add classifiers.
- [x] Add ticket service and routes.
- [x] Route toxicity, self-harm, and threat signals to escalation only.
- [x] Escalate duplicate billing, chargeback, disputes, and refund exceptions.
- [x] Escalate account lockout and account recovery cases.

## Phase 8: PII redaction, trace privacy, feedback loop
- [x] Add redaction module.
- [x] Add feedback endpoints.
- [x] Add trace privacy config.
- [x] Add dashboard feedback controls with issue categories.

## Phase 9: Observability, Langfuse/OpenTelemetry, metrics
- [x] Add trace helpers.
- [x] Add cost tracking.
- [x] Add metrics endpoint.
- [x] Add Prometheus-compatible metrics endpoint.
- [x] Add optional Langfuse trace mirroring.
- [x] Add token and cost estimates to traces and metrics.
- [x] Add request latency/error middleware and trace response header.
- [x] Add local trace inspection endpoint and dashboard view.

## Phase 10: React dashboard, full app Docker polish, CI mini-eval, demo polish, optional scheduled drift checks
- [x] Add React dashboard.
- [x] Add CI checks.
- [x] Add seed demo script.
- [x] Add manual test notes.
- [x] Add backend and frontend Dockerfiles.
- [x] Add full app Docker Compose services.
- [x] Auto-load sample docs for local no-key demo mode.
- [x] Add local eval drift check CLI and CI gate.
- [x] Add dependency-light verification script for compile, seed, golden eval, drift, ablation, frontend config, and wording scans.
- [x] Optional: scheduled drift checks.
