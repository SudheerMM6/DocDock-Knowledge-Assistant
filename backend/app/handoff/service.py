from __future__ import annotations

from datetime import UTC, datetime

from app.agent.tools import record_tool_call
from app.core.security import redact_pii
from app.core.state import APP_STATE, make_id
from app.schemas import AuditEvent, Classifications, HandoffRequest, RetrievedChunk

ALLOWED_TRANSITIONS = {
    "open": {"reviewed"},
    "reviewed": {"resolved"},
    "resolved": set(),
}


class InvalidHandoffTransition(ValueError):
    pass


def create_handoff(
    summary: str,
    reason: str,
    classifications: Classifications,
    confidence: float,
    trace_id: str,
    chunks: list[RetrievedChunk],
) -> HandoffRequest:
    now = datetime.now(UTC)
    redacted_summary = redact_pii(summary)
    sources = [chunk.citation for chunk in chunks]
    record_tool_call(
        "create_handoff_request",
        {"summary": redacted_summary, "reason": reason},
        trace_id,
        "created",
    )
    record_tool_call(
        "summarize_conversation_for_admin",
        {"summary": redacted_summary},
        trace_id,
        "summarized",
    )
    record_tool_call(
        "retrieve_document_sources",
        {"sources": sources},
        trace_id,
        "retrieved",
    )
    handoff = HandoffRequest(
        id=make_id("handoff"),
        status="open",
        summary=redacted_summary,
        reason=reason,
        intent=classifications.intent,
        confidence=confidence,
        trace_id=trace_id,
        retrieved_sources=sources,
        draft_response=(
            "Unsent draft — human review required. "
            "The available evidence does not authorize an automated action."
        ),
        created_at=now,
        updated_at=now,
    )
    APP_STATE.handoffs[handoff.id] = handoff
    record_tool_call(
        "create_admin_review_item",
        {"handoff_id": handoff.id, "draft_response": handoff.draft_response},
        trace_id,
        "created",
    )
    record_tool_call(
        "log_agent_decision",
        {"handoff_id": handoff.id, "route": "escalated", "reason": reason},
        trace_id,
        "recorded",
    )
    append_audit_event(handoff.id, "created", trace_id)
    return handoff


def transition_handoff(
    handoff_id: str,
    next_status: str,
    reviewer_note: str | None,
) -> HandoffRequest:
    handoff = APP_STATE.handoffs[handoff_id]
    if next_status not in ALLOWED_TRANSITIONS[handoff.status]:
        raise InvalidHandoffTransition(
            f"invalid handoff transition: {handoff.status} -> {next_status}"
        )
    updated = handoff.model_copy(
        update={
            "status": next_status,
            "updated_at": datetime.now(UTC),
        }
    )
    APP_STATE.handoffs[handoff_id] = updated
    detail = f"status:{next_status}"
    if reviewer_note:
        detail = f"{detail}; note:{redact_pii(reviewer_note)}"
    append_audit_event(handoff_id, detail, handoff.trace_id)
    return updated


def append_audit_event(handoff_id: str, action: str, trace_id: str) -> AuditEvent:
    event = AuditEvent(
        id=make_id("audit"),
        handoff_id=handoff_id,
        trace_id=trace_id,
        action=action,
        created_at=datetime.now(UTC),
    )
    APP_STATE.audit_events.append(event)
    return event
