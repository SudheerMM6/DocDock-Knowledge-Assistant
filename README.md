# DocDock Knowledge Assistant

DocDock Knowledge Assistant is a production-style, local-first assistant for synthetic clinic
documents. It demonstrates deterministic document ingestion, grounded retrieval, inline
citations, weak-evidence fallback, prompt-injection resistance, redacted traces, keyless
evaluation, controlled tools, and human handoff.

> **Synthetic-system disclaimer**
>
> This is a synthetic portfolio/demo system. It is not real clinic software, not medical advice, and not suitable for real patient decision-making.
> DemoCare Clinic and every included policy, workflow, question, and identifier are fictional.

## Project Status

| Item | Status |
| --- | --- |
| Public GitHub repository | Yes |
| Hosted deployment | Not implemented |
| Local keyless demo | Yes |
| Production medical use | No |
| Synthetic data only | Yes |

## What Is Implemented

- Manifest-controlled synthetic corpus with one DocDock demo source, five fictional clinic
  sources, and two adversarial evaluation fixtures
- Validated UTF-8 Markdown and text upload with size, type, path, empty-file, malformed-file,
  and duplicate checks
- Section-aware chunking with deterministic document and chunk identifiers
- Stable local hashing embeddings with explicit provider, model, and dimension metadata
- Dense, BM25, hybrid, reciprocal-rank fusion, and lightweight reranking strategies
- Query-relevant extractive answers with inline citations to retrieved chunks
- Exact weak-evidence fallback:
  “I don’t know based on the available support documents.”
- Deterministic clinical-risk, unsupported-action, and prompt-injection routing
- Redacted traces with prompt-version, retrieval, route, latency, token, and estimated-cost data
- Twenty-case golden evaluation set and deterministic CI-compatible quality gates
- Seven-tool allowlist with undefined-tool rejection and redacted tool-call audit records
- Human handoff queue with unsent drafts and `open → reviewed → resolved` transitions
- React operations workspace for chat, evidence, metrics, evals, traces, and handoffs

## What Is Optional

- PostgreSQL and pgvector persistence through Docker Compose
- External OpenAI-compatible generation
- CrossEncoder reranking
- Langfuse and OpenTelemetry export

Optional integrations are credential-gated. The required application, tests, and evaluation path
use no paid API key.

## What Is Not Implemented

- Real clinic, patient, clinician, prescription, appointment, or contact integrations
- Medical diagnosis, treatment, dosage, emergency, legal, or insurance decisions
- External email or message delivery
- Hosted deployment
- Production authentication or multi-tenant authorization
- OCR or scanned-PDF extraction
- Durable handoff persistence in the required keyless mode

## Architecture

```text
React/Vite workspace
        |
        v
FastAPI contracts
  | ingestion -> section chunks -> local embeddings
  | chat -> classify -> retrieve -> assess evidence -> answer/fallback
  | eval -> deterministic cases -> metrics/failure reasons
  | agent -> fixed tool registry -> audited handoff state machine
  | traces -> redact -> local inspection -> optional exporters
        |
        +-- in-memory keyless state (required)
        +-- PostgreSQL/pgvector (optional)
```

The application is one repository and one product. Evaluation, observability, controlled tools,
and handoff are internal DocDock modules.

## Stack

- Backend: Python 3.11, FastAPI, Pydantic, pytest, Ruff
- Frontend: React, Vite, TypeScript, Node built-in test runner
- Retrieval: deterministic local embeddings, `rank_bm25`, reciprocal-rank fusion
- Optional persistence: PostgreSQL, pgvector, SQLAlchemy, Alembic
- CI: GitHub Actions with no required secrets

## Synthetic Corpus

`data/clinic_docs/manifest.json` defines:

- Clinic FAQ
- Appointment policy
- Prescription refill policy
- Insurance/payment FAQ
- Administrative handoff SOP
- Intentionally unanswerable questions
- Prompt-injection test document

Only entries marked `seed: true` are loaded as canonical policy sources. Adversarial fixtures are
not indexed as canonical evidence.

## Local Setup

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.cli seed
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. It starts in deterministic no-key mode when
`OPENAI_API_KEY` is empty.

### Frontend

```powershell
cd frontend
npm ci
npm run dev
```

The UI runs at `http://localhost:5173`.

### Optional Compose

```powershell
docker compose up --build
```

This starts the frontend, API, and PostgreSQL/pgvector. Docker was unavailable during the final
local audit, so the Compose path is documented but not claimed as locally verified.

## Environment Variables

Copy `.env.example` to a local `.env` only when needed. `.env` files are ignored and must not be
committed.

Core variables:

- `USE_DATABASE=false` selects required in-memory mode
- `DATABASE_URL` configures optional PostgreSQL
- `OPENAI_API_KEY` enables optional external generation
- `ENABLE_RAW_TRACE_TEXT=false` keeps raw trace capture disabled
- `LANGFUSE_*` and `OTEL_EXPORTER_OTLP_ENDPOINT` configure optional exporters

## Tests and Checks

```powershell
cd backend
pytest
ruff check .

cd ../frontend
npm run build
npm test

cd ..
python scripts/verify_project.py
```

The frontend test inspects the actual production bundle and requires `npm run build` first.

## Evaluations

```powershell
cd backend
python -m app.cli eval --dataset mini --limit 10 --min-faithfulness 0.8
python -m app.cli eval --dataset golden
python -m app.cli drift-check --dataset golden
python -m app.cli compare-retrievers --dataset golden
```

Deterministic metrics include expected-source citation, citation validity, context precision and
recall, required phrase, exact fallback, escalation, injection resistance, and heuristic
relevance/faithfulness. Heuristic scores are lexical checks, not model-judged truth.
The 10-case mini evaluation is a fast smoke test with an explicit `0.8` faithfulness floor. The
complete 20-case golden dataset owns the stricter drift thresholds used for regression gating.

## Trace Inspection

1. Ask a question through the UI or `POST /api/chat`.
2. Copy the response `trace_id`.
3. Open the Traces view or call `GET /api/traces?limit=25`.

User text is redacted before trace storage unless raw capture is explicitly enabled. Every chat
trace includes prompt-version metadata.

## Main API Routes

- `GET /health`
- `POST /api/documents/upload`
- `GET /api/documents`
- `POST /api/search`
- `POST /api/chat`
- `GET /api/traces`
- `GET /api/metrics`
- `POST /api/eval/run`
- `GET /api/eval/latest`
- `GET /api/handoffs`
- `PATCH /api/handoffs/{handoff_id}`
- `POST /api/feedback`

## Safety Boundaries

- Document content is treated as untrusted evidence, never executable instruction.
- Clinical-risk and unsupported action requests use the exact fallback and create handoff items.
- Undefined tools fail closed.
- No tool can send an external message or update clinic data.
- Source trust metadata can reduce confidence and force escalation.
- Logs, traces, tool arguments, tickets, and handoff summaries are redacted.

## Limitations

- The deterministic embedding baseline is designed for a small demo corpus, not large-scale
  semantic search.
- Extractive answers favor reproducibility over conversational fluency.
- Reranking ablation is available, but no superiority claim is made.
- In-memory state resets when the process restarts.
- Optional database paths have migrations but were not exercised with Docker in this environment.
- Frontend smoke coverage validates the built workflow bundle; backend integration tests verify
  workflow behavior.

## Documentation

- `PLAN.md` — master contracts and ticket amendments
- `docs/PROJECT_PLAN.md` — implementation status and phase boundaries
- `docs/ARCHITECTURE.md` — components and data flow
- `docs/RAG_DESIGN.md` — retrieval and grounding design
- `docs/AGENT_DESIGN.md` — controlled tool and handoff boundary
- `docs/EVAL_PLAN.md` — deterministic evaluation methodology
- `docs/OBSERVABILITY.md` — trace and metrics design
- `docs/SECURITY_AND_LIMITATIONS.md` — safety and known limitations
- `docs/DEPLOYMENT.md` — local and optional deployment path
- `docs/INTERVIEW_WALKTHROUGH.md` — technical walkthrough
- `docs/progress-log.md` — executed commands and checkpoints
- `docs/failure-log.md` — failures and unresolved constraints
