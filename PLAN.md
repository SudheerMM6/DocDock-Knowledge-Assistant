# DocDock Knowledge Assistant Plan

## Revised Plan Summary
DocDock Knowledge Assistant is one production-style local AI support platform for synthetic
clinic documents. RAG, citations, evaluation, observability, controlled tools, feedback, and
human handoff remain internal modules of this project. The original support prototype was the
implementation baseline for the completed DocDock migration, not a second product.

Core rules:
- Use "production-style" for maturity claims.
- Use the exact fallback sentence: "I don’t know based on the available support documents."
- Support no-key demo mode with deterministic extractive answers.
- Redact logs and traces by default.
- Log prompt versions for every chat trace.
- Store source trust metadata and route stale, non-canonical, superseded, or conflicting sources to escalation.

## Coding Agent Execution Protocol

`docs/CODING_AGENT_PROTOCOL.md` is mandatory for every implementation ticket. Work must proceed
one ticket at a time using inspect, restate, edit, test, report, and review boundaries. The agent
must stop after each ticket unless the user explicitly requests automatic continuation.

The protocol also defines:

- The required ticket completion report
- Meaningful testing and mocking boundaries
- The eight-file and one-architectural-layer diff limit
- Dependency justification requirements
- Reversible migration requirements
- Security review and secret-scanning expectations
- Per-phase quality gates and failure-log handling

No implementation ticket authorizes a commit, push, deployment, or GitHub setting change.

## Master Ticket Roadmap Amendments

These amendments are part of the DocDock master plan and take precedence over any earlier,
broader ticket wording. Existing architecture and endpoint contracts in this file remain the
baseline contracts to protect during migration.

### Phase 0 Additions

| Priority | Ticket | Dependencies | Done when | Test/check |
|---|---|---|---|---|
| Must-have | **P0-0: Create the coding-agent execution protocol.** Add the canonical ticket loop, reports, stopping rule, diff limit, dependency and schema discipline, mocking policy, security checks, and phase gates. | None | `docs/CODING_AGENT_PROTOCOL.md`, `AGENTS.md`, and this plan agree; documentation checks pass. | `python scripts/verify_project.py`; `git diff --check` |
| Must-have | **P0-5: Add contract tests for existing API behavior before migration.** Freeze current health, upload, search, chat, fallback, citation, trace, ticket, feedback, eval, and metrics response behavior before domain or schema changes. | P0-0 | Tests exercise actual FastAPI routes and existing internal services; they assert the exact fallback and prompt-version metadata; known gaps are logged. | `cd backend; pytest tests/test_api_contracts.py` |

P0-5 must be completed before changing existing endpoint schemas or replacing the current
runtime domain fixtures.

### Phase 1 Schema Split

The former broad Phase 1 schema ticket is replaced by four ordered migrations. Each migration
must have an upgrade, downgrade, fixture, relationship/index explanation, focused test, and
rollback instruction.

| Priority | Ticket | Dependencies | Done when | Test/check |
|---|---|---|---|---|
| Must-have | **P1-1A: Add the minimal documents, chunks, chat, and traces schema.** Cover source trust metadata, deterministic chunk identity, conversations/messages, citations, retrieval traces, and prompt versions. | P0-5 | Core relationships and lookup indexes are documented; database and no-database paths preserve API contracts. | `cd backend; pytest tests/test_migrations.py tests/test_api_contracts.py` |
| Must-have | **P1-1B: Add evaluation tables.** Add versioned datasets, cases, runs, and per-case results without coupling them to agent workflow tables. | P1-1A | Dataset/run relationships and version/checksum indexes are documented; fixture persists one deterministic eval. | `cd backend; pytest tests/test_eval_persistence.py tests/test_migrations.py` |
| Must-have | **P1-1C: Add agent, handoff, and audit tables.** Add allowlisted tool-call records, handoff requests, admin review items, and append-only audit events. | P1-1A | State relationships, protected fields, transition constraints, and audit indexes are documented and tested. | `cd backend; pytest tests/test_handoff_persistence.py tests/test_migrations.py` |
| Must-have | **P1-1D: Add cost and latency tables.** Store per-stage provider/model versions, token estimates, cost estimates, latency, and trace links. | P1-1A | Units and nullable keyless fields are documented; fixture covers zero-cost deterministic mode. | `cd backend; pytest tests/test_cost_latency_persistence.py tests/test_migrations.py` |

### Phase 1 Authorization Addition

| Priority | Ticket | Dependencies | Done when | Test/check |
|---|---|---|---|---|
| Must-have | **P1-4: Add an authorization regression matrix.** Cover anonymous, invalid-token, viewer, staff, and admin access for chat, document mutation, traces, eval execution, handoff review, and role management. | Phase 1 auth adapter and protected routes | The matrix is documented and enforced through parameterized API tests; client-supplied role fields cannot bypass server authorization. | `cd backend; pytest tests/test_authorization_matrix.py` |

### Phase 6 Documentation Addition

| Priority | Ticket | Dependencies | Done when | Test/check |
|---|---|---|---|---|
| Must-have | **P6-5: Document evaluation failure examples.** Record representative retrieval miss, invalid citation, incorrect fallback, missed escalation, injection failure, and latency regression outputs with diagnosis and remediation steps. | Deterministic evaluators and persisted eval results | Examples are explicitly labeled synthetic, link metrics to failure causes, and do not present invented values as executed results. | Run the documented mock eval and verify each example against its real output shape. |

### Phase 10 Audit Addition

| Priority | Ticket | Dependencies | Done when | Test/check |
|---|---|---|---|---|
| Must-have | **P10-5: Run the final fresh-clone audit.** From a clean temporary clone, follow only checked-in documentation to configure keyless mode, migrate, seed, test, run the mock eval, build, and inspect the demo. | All required Phase 10 documentation and release checks | Every command and result is recorded; failures remain in the failure log; no local untracked file or secret is required. | Backend tests; frontend tests; lint/typecheck; mock eval; secret scan; build; `python scripts/verify_project.py` |

## Per-Phase Completion Gate

At the end of every phase, run the backend tests, frontend tests, available lint and type
checks, applicable mock eval smoke test, configured secret scan, and build checks specified in
`docs/CODING_AGENT_PROTOCOL.md`. A missing command or tool is an incomplete gate, not a pass.
Record failures in `docs/failure-log.md` without hiding or deleting them.

## Corrected Architecture
Backend:
- FastAPI exposes health, ingestion, search, chat, tickets, feedback, eval, and metrics APIs.
- PostgreSQL stores documents, chunks, conversations, tickets, eval runs, feedback, prompt versions, source metadata, and metrics snapshots.
- pgvector stores dense embeddings.
- Docker Compose starts local PostgreSQL with pgvector in Phase 2.
- Alembic manages the database, including pgvector enablement and initial table creation.
- Runtime storage uses an optional repository layer. `USE_DATABASE=true` persists documents, chunks, tickets, feedback, eval runs, traces, messages, and prompt versions; `USE_DATABASE=false` keeps the no-key demo in memory.
- `rank_bm25` provides true BM25 sparse retrieval over indexed chunks.
- Hybrid retrieval combines dense and BM25 with reciprocal-rank fusion.
- Reranking produces `rerank_score` and `final_rank`.
- No-key mode generates deterministic extractive answers from retrieved chunks.
- OpenTelemetry and Langfuse hooks record redacted input, prompt version, source IDs, scores, latency, estimated cost, fallback reason, and errors.
- Langfuse mirroring is optional and credential-gated; local mode does not require external observability services.

Frontend:
- React/TypeScript document console for chat, citations, confidence, route, feedback, escalation state, and trace IDs.
- Admin dashboard for documents, tickets, feedback, eval runs, retriever ablations, metrics, and trace links.

## Corrected Folder Structure
```text
backend/
  alembic/
    versions/
      0001_enable_pgvector.py
      0002_initial_tables.py
  alembic.ini
  pyproject.toml
  requirements.txt
  app/
    api/{chat,documents,search,tickets,feedback,evals,metrics}.py
    core/{config,logging,tracing,security}.py
    db/
      models.py
      session.py
    ingestion/{loaders,chunking,indexing,pii_redaction}.py
    rag/{query_rewrite,dense_retriever,bm25_retriever,hybrid_retriever,reranker,generator,confidence,citations,conflicts}.py
    classifiers/{intent,toxicity,sentiment_urgency}.py
    evaluation/{golden_set,evaluators,regression_runner,ablation}.py
    observability/{spans,cost,feedback}.py
    prompts/{support_answer_v1.md,query_rewrite_v1.md,intent_classifier_v1.md}
  tests/
frontend/src/{pages,components,api,charts,types}/
data/clinic_docs/
data/eval/golden_questions.jsonl
docs/
  decisions/{001-project-scope.md,002-sparse-retrieval-choice.md,003-trace-redaction-policy.md}
  experiments/retrieval-ablation-001.md
  CODING_AGENT_PROTOCOL.md
  demo-script.md
  manual-test-notes.md
  failure-log.md
scripts/seed_demo.py
docker-compose.yml
AGENTS.md
PLAN.md
TODO.md
README.md
.env.example
.gitignore
```

Document and chunk metadata:
- `source_owner`
- `source_type`
- `version`
- `effective_date`
- `is_canonical`
- `supersedes`
- `last_reviewed_at`

## Endpoint Contracts
### `GET /health`
Response: `{status, app_env, version, database, vector_index, sparse_index, demo_mode}`.

### `POST /api/documents/upload`
Multipart: `file`, `source_owner`, `source_type`, `version`, `effective_date`, `is_canonical`, `supersedes?`, `last_reviewed_at?`.
Response: `{document_id, chunks_created, indexed_dense, indexed_sparse, warnings}`.

### `GET /api/documents`
Query: `source_type?`, `is_canonical?`, `owner?`.
Response: `{documents:[{id,title,metadata,chunk_count,indexed_at}]}`.

### `POST /api/search`
Request: `{query, top_k, strategy:"dense"|"sparse"|"hybrid"|"hybrid_rerank", filters?, include_scores}`.
Response: `{results:[{chunk_id,document_id,text,citation,metadata,dense_score,bm25_score,rrf_score,rerank_score,final_rank}], trace_id}`.
Filters apply to document/chunk source metadata such as `source_owner`, `source_type`, `version`, and `is_canonical`.

### `POST /api/chat`
Request: `{session_id?, user_id?, message, top_k?, force_no_key_mode?}`.
Response: `{message_id, answer, citations, confidence, route:"answered"|"fallback"|"escalated", ticket_id?, classifications, retrieved_chunks:[{chunk_id,document_id,citation,metadata,dense_score,bm25_score,rrf_score,rerank_score,final_rank}], prompt_versions, fallback_reason?, trace_id}`.

### `GET /api/tickets`
Query: `status?`, `urgency?`, `intent?`.
Response: `{tickets:[{id,status,summary,intent,urgency,confidence,trace_id,created_at,updated_at}]}`.

### `PATCH /api/tickets/{ticket_id}`
Request: `{status, assignee?, resolution_note?}`.
Response: `{ticket}`.

### `GET /api/handoffs`
Query: `status?`.
Response: `{handoffs:[{id,status,summary,reason,intent,confidence,trace_id,retrieved_sources,draft_response,created_at,updated_at}]}`.

### `PATCH /api/handoffs/{handoff_id}`
Request: `{status:"reviewed"|"resolved", reviewer_note?}`.
Response: `{handoff}`.

### `POST /api/feedback`
Request: `{message_id?, trace_id, rating:"up"|"down", issue_category:"wrong_answer"|"missing_citation"|"bad_retrieval"|"hallucination"|"should_have_escalated"|"other", correction?, expected_source_ids?}`.
Response: `{feedback_id, stored}`.

### `GET /api/feedback`
Query: `rating?`, `issue_category?`, `since?`.
Response: `{feedback:[{id,trace_id,rating,issue_category,correction,created_at}]}`.

### `POST /api/eval/run`
Request: `{dataset:"golden"|"mini", retriever_strategy?, limit?}`.
Response: `{eval_run_id, scores, failures, dashboard_url?}`.

### `GET /api/eval/latest`
Response: `{eval_run_id, dataset, retriever_strategy, scores, failure_count, created_at, dashboard_url?}`.

### `POST /api/eval/compare-retrievers`
Request: `{dataset:"golden"|"mini", limit?}`.
Response: `{comparison:[{strategy,citation_accuracy,context_precision,context_recall,fallback_correctness,escalation_correctness,latency_ms,estimated_cost}]}`.

### `GET /api/metrics`
Response: `{documents, chunks, retrieval_success_rate, fallback_rate, escalation_count, eval_pass_rate, p50_latency_ms, p95_latency_ms, estimated_cost, error_rate}`.

### `GET /api/metrics/prometheus`
Response: Prometheus text exposition for the same core counters and gauges.

### `GET /api/traces`
Query: `limit?`.
Response: `{traces:[{trace_id,route,created_at,redacted_user_text,raw_text_enabled,prompt_versions,retrieved_chunk_ids,confidence,estimated_input_tokens,estimated_output_tokens,estimated_cost,result_count,route_outcome,error}]}`.

## Risk List
- `rank_bm25` is accurate and simple for local v1 but will need replacement for larger corpora.
- No-key extractive answers are less conversational but make local demos reliable.
- Reranking adds latency and must earn its place through ablation results.
- Trace privacy can fail if raw text bypasses the redaction layer.
- Source conflict detection depends on complete metadata.
- LLM-as-judge metrics are noisy, so deterministic checks remain required.
- Toxicity, self-harm, and threat routing must classify and escalate only. The system must not provide mental-health, legal, or safety advice.

## Acceptance Criteria
- Docs are technical and contain no career-marketing, self-promotion, or recruiting-oriented wording.
- Local PostgreSQL + pgvector is runnable through Docker Compose.
- Alembic includes pgvector enablement and initial table migrations.
- Tests assert the exact fallback sentence.
- Search and chat responses expose `dense_score`, `bm25_score`, `rrf_score`, `rerank_score`, and `final_rank`.
- `GET /api/eval/latest` returns the latest stored eval summary without rerunning evaluation.
- Feedback records include `issue_category`.
- No-key mode supports ingestion, search, citations, fallback, tickets, metrics, feedback, and evals.
- Retrieved stale, non-canonical, superseded, or conflicting sources reduce confidence and route to escalation.
