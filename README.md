# PlayerSupport AI Copilot

PlayerSupport AI Copilot is a production-style local AI support platform for player/customer support workflows. It provides document ingestion, grounded retrieval, cited answers, fallback behavior, escalation tickets, evaluation runs, feedback capture, metrics, and observability hooks.

## Stack
- Backend: FastAPI, Pydantic, SQLAlchemy, Alembic
- Database: PostgreSQL with pgvector
- Retrieval: local dense hashing baseline, `rank_bm25` sparse retrieval, reciprocal-rank fusion, lightweight reranking
- Evaluation: golden questions, deterministic scoring, optional LLM-as-judge extension point
- Frontend: React + Vite + TypeScript

## Local Backend Setup
```powershell
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
pip install -r requirements-optional.txt  # optional LLM, observability, and CrossEncoder integrations
cd ..
docker compose up -d db
cd backend
alembic upgrade head
uvicorn app.main:app --reload
```

The app runs without an LLM API key. In no-key mode it uses deterministic extractive answers from retrieved chunks and still supports ingestion, search, citations, fallback, tickets, metrics, feedback, and evals.

When `OPENAI_API_KEY` is set and `GENERATION_MODEL` names a supported model, chat can use the optional grounded LLM generation path. If the model call fails or returns an uncited answer, the backend falls back to deterministic extractive generation.

The backend auto-loads the sample support documents on startup when the in-memory demo index is empty.

## Docker Setup
```powershell
docker compose up --build
```

Services:
- API: `http://localhost:8000`
- Frontend: `http://localhost:5173`
- PostgreSQL/pgvector: `localhost:5432`

The API container runs `alembic upgrade head` before startup.

## Seed Demo
```powershell
python scripts/seed_demo.py
```

The script ingests sample support docs, creates sample tickets, runs a mini eval, and prints demo questions.

## Local Eval Commands
```powershell
cd backend
python -m app.cli seed
python -m app.cli eval --dataset mini --limit 10
python -m app.cli eval --dataset golden --min-faithfulness 0.8
python -m app.cli compare-retrievers --dataset mini --limit 10
python -m app.cli drift-check --dataset golden
```

## Dependency-Light Verification
```powershell
python scripts/verify_project.py
```

This checks Python compilation, the seed demo, full golden eval, drift gate, retriever ablation, frontend config parsing, and documentation wording without requiring FastAPI, pytest, or frontend packages to be installed first.

The CI workflow also supports weekly scheduled drift checks and manual dispatch.

## Useful Endpoints
- `GET /health`
- `POST /api/documents/upload`
- `GET /api/documents`
- `POST /api/search`
- `POST /api/chat`
- `GET /api/tickets`
- `PATCH /api/tickets/{ticket_id}`
- `POST /api/feedback`
- `GET /api/feedback`
- `POST /api/eval/run`
- `GET /api/eval/latest`
- `POST /api/eval/compare-retrievers`
- `GET /api/metrics`
- `GET /api/metrics/prometheus`
- `GET /api/traces`

## Testing
```powershell
cd backend
pytest
ruff check .
```
