from __future__ import annotations

from datetime import UTC, datetime

from app.core.security import redact_pii
from app.core.state import APP_STATE, make_id
from app.schemas import Classifications, RetrievedChunk, Ticket


def create_ticket(
    summary: str,
    classifications: Classifications,
    confidence: float,
    trace_id: str,
    chunks: list[RetrievedChunk],
) -> Ticket:
    now = datetime.now(UTC)
    ticket = Ticket(
        id=make_id("ticket"),
        status="open",
        summary=summary,
        intent=classifications.intent,
        urgency=classifications.urgency,
        confidence=confidence,
        trace_id=trace_id,
        created_at=now,
        updated_at=now,
    )
    APP_STATE.tickets[ticket.id] = ticket
    from app.db.repository import persist_ticket

    persist_ticket(
        ticket,
        payload={
            "retrieved_sources": [chunk.citation for chunk in chunks],
            "redacted_summary": redact_pii(summary),
            "intent": classifications.intent,
            "urgency": classifications.urgency,
            "toxicity": classifications.toxicity,
            "confidence": confidence,
            "trace_id": trace_id,
        },
    )
    return ticket
