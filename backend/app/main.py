import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, documents, evals, feedback, handoffs, metrics, search, tickets, traces
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.state import APP_STATE
from app.core.tracing import trace_payload
from app.db.repository import (
    check_database_connection,
    load_documents_into_memory,
    load_operational_state_into_memory,
    register_prompt_versions,
)
from app.ingestion.seed import seed_sample_documents_if_empty
from app.schemas import HealthResponse

configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    load_documents_into_memory()
    load_operational_state_into_memory()
    seed_sample_documents_if_empty()
    register_prompt_versions()
    yield


app = FastAPI(
    title="DocDock Knowledge Assistant",
    version=settings.app_version,
    description=(
        "Production-style local assistant for synthetic clinic documents with grounded RAG, "
        "evaluation, observability, and human handoff."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(search.router)
app.include_router(chat.router)
app.include_router(tickets.router)
app.include_router(handoffs.router)
app.include_router(feedback.router)
app.include_router(evals.router)
app.include_router(metrics.router)
app.include_router(traces.router)


@app.middleware("http")
async def request_metrics_middleware(request: Request, call_next):
    started = time.perf_counter()
    trace = trace_payload(
        f"{request.method} {request.url.path}",
        route="http",
        method=request.method,
        path=request.url.path,
    )
    try:
        response = await call_next(request)
    except Exception:
        APP_STATE.error_count += 1
        raise
    finally:
        APP_STATE.latencies_ms.append((time.perf_counter() - started) * 1000)
    response.headers["x-trace-id"] = str(trace["trace_id"])
    return response


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        app_env=settings.app_env,
        version=settings.app_version,
        database=check_database_connection(),
        vector_index="local-hashing-v1",
        sparse_index="rank_bm25",
        demo_mode=settings.demo_mode,
    )
