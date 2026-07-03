from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.core.security import redact_pii
from app.core.state import APP_STATE, make_id
from app.schemas import FeedbackRecord, SourceMetadata, Ticket


def database_enabled() -> bool:
    return settings.use_database


def _dependencies_available() -> bool:
    try:
        import sqlalchemy  # noqa: F401
    except Exception:
        return False
    return True


def persist_document(document_id: str) -> None:
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import Chunk, Document
    from app.db.session import SessionLocal

    doc = APP_STATE.documents[document_id]
    with SessionLocal() as session:
        existing = session.get(Document, document_id)
        if existing is None:
            session.add(
                Document(
                    id=document_id,
                    title=doc["title"],
                    text=doc["text"],
                    metadata_json=doc["metadata"].model_dump(),
                    indexed_at=doc["indexed_at"],
                )
            )
        for chunk in APP_STATE.chunks.values():
            if chunk["document_id"] != document_id or session.get(Chunk, chunk["id"]) is not None:
                continue
            session.add(
                Chunk(
                    id=chunk["id"],
                    document_id=document_id,
                    text=chunk["text"],
                    citation=chunk["citation"],
                    metadata_json=chunk["metadata"].model_dump(),
                    embedding=chunk["embedding"],
                )
            )
        session.commit()


def load_documents_into_memory() -> int:
    if not database_enabled() or not _dependencies_available():
        return 0
    from app.db.models import Chunk, Document
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        docs = session.query(Document).all()
        chunks = session.query(Chunk).all()
        for doc in docs:
            APP_STATE.documents[doc.id] = {
                "id": doc.id,
                "title": doc.title,
                "text": doc.text,
                "metadata": SourceMetadata(**doc.metadata_json),
                "indexed_at": doc.indexed_at,
            }
        for chunk in chunks:
            APP_STATE.chunks[chunk.id] = {
                "id": chunk.id,
                "document_id": chunk.document_id,
                "text": chunk.text,
                "citation": chunk.citation,
                "metadata": SourceMetadata(**chunk.metadata_json),
                "embedding": list(chunk.embedding or []),
            }
    return len(APP_STATE.documents)


def load_operational_state_into_memory() -> dict[str, int]:
    if not database_enabled() or not _dependencies_available():
        return {"tickets": 0, "feedback": 0, "eval_runs": 0}
    from app.db.models import EvalRunModel, FeedbackModel, TicketModel
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        tickets = session.query(TicketModel).all()
        feedback = session.query(FeedbackModel).all()
        eval_runs = session.query(EvalRunModel).order_by(EvalRunModel.created_at.asc()).all()

        for row in tickets:
            APP_STATE.tickets[row.id] = Ticket(
                id=row.id,
                status=row.status,
                summary=row.summary,
                intent=row.intent,
                urgency=row.urgency,
                confidence=row.confidence,
                trace_id=row.trace_id,
                created_at=row.created_at,
                updated_at=row.updated_at,
            )
        for row in feedback:
            APP_STATE.feedback[row.id] = FeedbackRecord(
                id=row.id,
                message_id=row.message_id,
                trace_id=row.trace_id,
                rating=row.rating,
                issue_category=row.issue_category,
                correction=row.correction,
                expected_source_ids=row.expected_source_ids,
                created_at=row.created_at,
            )
        APP_STATE.eval_runs = [
            {
                "eval_run_id": row.id,
                "dataset": row.dataset,
                "retriever_strategy": row.retriever_strategy,
                "scores": row.scores,
                "failures": row.failures,
                "failure_count": len(row.failures),
                "created_at": row.created_at,
                "dashboard_url": "/eval",
            }
            for row in eval_runs
        ]
    return {
        "tickets": len(APP_STATE.tickets),
        "feedback": len(APP_STATE.feedback),
        "eval_runs": len(APP_STATE.eval_runs),
    }


def persist_ticket(ticket: Ticket, payload: dict[str, Any] | None = None) -> None:
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import TicketModel
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        existing = session.get(TicketModel, ticket.id)
        values = {
            "status": ticket.status,
            "summary": ticket.summary,
            "intent": ticket.intent,
            "urgency": ticket.urgency,
            "confidence": ticket.confidence,
            "trace_id": ticket.trace_id,
            "payload": payload or {},
            "updated_at": ticket.updated_at,
        }
        if existing is None:
            session.add(TicketModel(id=ticket.id, created_at=ticket.created_at, **values))
        else:
            for key, value in values.items():
                setattr(existing, key, value)
        session.commit()


def persist_feedback(record: FeedbackRecord) -> None:
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import FeedbackModel
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        if session.get(FeedbackModel, record.id) is None:
            session.add(
                FeedbackModel(
                    id=record.id,
                    message_id=record.message_id,
                    trace_id=record.trace_id,
                    rating=record.rating,
                    issue_category=record.issue_category,
                    correction=record.correction,
                    expected_source_ids=record.expected_source_ids,
                    created_at=record.created_at,
                )
            )
        session.commit()


def persist_eval_run(run: dict[str, Any]) -> None:
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import EvalRunModel
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        if session.get(EvalRunModel, run["eval_run_id"]) is None:
            session.add(
                EvalRunModel(
                    id=run["eval_run_id"],
                    dataset=run["dataset"],
                    retriever_strategy=run["retriever_strategy"],
                    scores=run["scores"],
                    failures=run["failures"],
                    created_at=run["created_at"],
                )
            )
        session.commit()


def load_latest_eval_run() -> dict[str, Any] | None:
    if not database_enabled() or not _dependencies_available():
        return None
    from app.db.models import EvalRunModel
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        run = session.query(EvalRunModel).order_by(EvalRunModel.created_at.desc()).first()
        if run is None:
            return None
        return {
            "eval_run_id": run.id,
            "dataset": run.dataset,
            "retriever_strategy": run.retriever_strategy,
            "scores": run.scores,
            "failures": run.failures,
            "failure_count": len(run.failures),
            "created_at": run.created_at,
            "dashboard_url": "/eval",
        }


def persist_trace_event(trace_id: str, event_type: str, payload: dict[str, Any]) -> None:
    from app.observability.langfuse_client import publish_trace_event

    publish_trace_event(trace_id, event_type, payload)
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import TraceEvent
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        session.add(
            TraceEvent(
                id=make_id("trace_event"),
                trace_id=trace_id,
                event_type=event_type,
                payload=payload,
                created_at=datetime.now(UTC),
            )
        )
        session.commit()


def persist_metric_snapshot(payload: dict[str, Any]) -> None:
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import MetricSnapshot
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        session.add(
            MetricSnapshot(
                id=make_id("metric"),
                payload=payload,
                created_at=datetime.now(UTC),
            )
        )
        session.commit()


def check_database_connection() -> str:
    if not database_enabled():
        return "disabled"
    if not _dependencies_available():
        return "dependencies_unavailable"
    from sqlalchemy import text

    from app.db.session import SessionLocal

    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1"))
        return "ok"
    except Exception as exc:  # pragma: no cover - depends on external DB state
        return f"error:{exc.__class__.__name__}"


def persist_message(
    message_id: str,
    conversation_id: str | None,
    role: str,
    text: str,
    route: str | None,
    trace_id: str,
    prompt_versions: dict[str, str],
) -> None:
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import Conversation, Message
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        if conversation_id and session.get(Conversation, conversation_id) is None:
            session.add(Conversation(id=conversation_id, created_at=datetime.now(UTC)))
        session.add(
            Message(
                id=message_id,
                conversation_id=conversation_id,
                role=role,
                redacted_text=redact_pii(text),
                route=route,
                trace_id=trace_id,
                prompt_versions=prompt_versions,
                created_at=datetime.now(UTC),
            )
        )
        session.commit()


def register_prompt_versions() -> None:
    if not database_enabled() or not _dependencies_available():
        return
    from app.db.models import PromptVersion
    from app.db.session import SessionLocal

    prompt_dir = Path(__file__).resolve().parents[1] / "prompts"
    with SessionLocal() as session:
        for path in prompt_dir.glob("*.md"):
            text = path.read_text(encoding="utf-8")
            version = path.stem
            name = version.rsplit("_", 1)[0]
            checksum = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if session.get(PromptVersion, (name, version)) is None:
                session.add(
                    PromptVersion(
                        name=name,
                        version=version,
                        path=str(path),
                        checksum=checksum,
                        created_at=datetime.now(UTC),
                    )
                )
        session.commit()
