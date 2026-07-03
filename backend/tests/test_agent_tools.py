from __future__ import annotations

import pytest

from app.agent.tools import (
    TOOL_REGISTRY,
    UndefinedToolError,
    record_tool_call,
    require_tool,
)
from app.core.state import APP_STATE

EXPECTED_TOOLS = {
    "search_uploaded_documents",
    "classify_user_intent",
    "create_handoff_request",
    "summarize_conversation_for_admin",
    "retrieve_document_sources",
    "create_admin_review_item",
    "log_agent_decision",
}


def setup_function() -> None:
    APP_STATE.reset()


def test_registry_contains_only_approved_tools() -> None:
    assert set(TOOL_REGISTRY) == EXPECTED_TOOLS
    assert all("send" not in tool_name for tool_name in TOOL_REGISTRY)


def test_undefined_tool_is_rejected_without_audit_record() -> None:
    with pytest.raises(UndefinedToolError, match="undefined agent tool"):
        require_tool("send_external_message")
    assert APP_STATE.agent_tool_calls == []


def test_tool_call_arguments_are_redacted_and_logged() -> None:
    record = record_tool_call(
        "log_agent_decision",
        {
            "summary": (
                "Contact visitor@example.com about record DEMO-ABC123 after review."
            )
        },
        trace_id="trace_tool",
        outcome="recorded",
    )
    assert record.tool_name == "log_agent_decision"
    assert "visitor@example.com" not in str(record.redacted_arguments)
    assert "DEMO-ABC123" not in str(record.redacted_arguments)
    assert "[REDACTED_EMAIL]" in str(record.redacted_arguments)
    assert "[REDACTED_RECORD]" in str(record.redacted_arguments)
    assert APP_STATE.agent_tool_calls == [record]
