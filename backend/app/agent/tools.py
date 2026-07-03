from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal

from app.core.security import redact_pii
from app.core.state import APP_STATE, make_id
from app.schemas import AgentToolCall

ToolEffect = Literal["read", "internal_write", "audit"]


@dataclass(frozen=True)
class ToolSpec:
    name: str
    effect: ToolEffect
    description: str


TOOL_REGISTRY: dict[str, ToolSpec] = {
    "search_uploaded_documents": ToolSpec(
        "search_uploaded_documents",
        "read",
        "Search indexed synthetic clinic documents.",
    ),
    "classify_user_intent": ToolSpec(
        "classify_user_intent",
        "read",
        "Classify a request with deterministic local rules.",
    ),
    "create_handoff_request": ToolSpec(
        "create_handoff_request",
        "internal_write",
        "Create an internal human-review request.",
    ),
    "summarize_conversation_for_admin": ToolSpec(
        "summarize_conversation_for_admin",
        "read",
        "Create a redacted summary for a reviewer.",
    ),
    "retrieve_document_sources": ToolSpec(
        "retrieve_document_sources",
        "read",
        "Return sources already retrieved for the current trace.",
    ),
    "create_admin_review_item": ToolSpec(
        "create_admin_review_item",
        "internal_write",
        "Create an internal unsent review draft.",
    ),
    "log_agent_decision": ToolSpec(
        "log_agent_decision",
        "audit",
        "Record a bounded workflow decision.",
    ),
}


class UndefinedToolError(ValueError):
    pass


def require_tool(tool_name: str) -> ToolSpec:
    try:
        return TOOL_REGISTRY[tool_name]
    except KeyError as exc:
        raise UndefinedToolError(f"undefined agent tool: {tool_name}") from exc


def record_tool_call(
    tool_name: str,
    arguments: dict[str, Any],
    trace_id: str,
    outcome: str,
) -> AgentToolCall:
    require_tool(tool_name)
    record = AgentToolCall(
        id=make_id("tool"),
        trace_id=trace_id,
        tool_name=tool_name,
        redacted_arguments=redact_arguments(arguments),
        outcome=outcome,
        created_at=datetime.now(UTC),
    )
    APP_STATE.agent_tool_calls.append(record)
    return record


def redact_arguments(arguments: dict[str, Any]) -> dict[str, Any]:
    redacted: dict[str, Any] = {}
    for key, value in arguments.items():
        if isinstance(value, str):
            redacted[key] = redact_pii(value)
        elif isinstance(value, dict):
            redacted[key] = redact_arguments(value)
        elif isinstance(value, list):
            redacted[key] = [
                redact_pii(item) if isinstance(item, str) else item for item in value
            ]
        else:
            redacted[key] = value
    return redacted
