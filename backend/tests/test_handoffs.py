from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.state import APP_STATE
from app.ingestion.seed import seed_sample_documents_if_empty
from app.main import app

client = TestClient(app)


def setup_function() -> None:
    APP_STATE.reset()
    seed_sample_documents_if_empty()


def test_risky_question_creates_audited_handoff_and_tool_calls() -> None:
    response = client.post(
        "/api/chat",
        json={"message": "Which medication should I choose?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["route"] == "escalated"
    assert body["handoff_id"]
    handoff = APP_STATE.handoffs[body["handoff_id"]]
    assert handoff.status == "open"
    assert "Unsent draft" in handoff.draft_response
    assert APP_STATE.audit_events[-1].action == "created"
    called = {record.tool_name for record in APP_STATE.agent_tool_calls}
    assert {
        "classify_user_intent",
        "search_uploaded_documents",
        "create_handoff_request",
        "summarize_conversation_for_admin",
        "retrieve_document_sources",
        "create_admin_review_item",
        "log_agent_decision",
    } <= called


def test_handoff_api_enforces_ordered_state_transitions() -> None:
    chat = client.post(
        "/api/chat",
        json={"message": "What is tomorrow's live appointment availability?"},
    )
    handoff_id = chat.json()["handoff_id"]
    invalid = client.patch(
        f"/api/handoffs/{handoff_id}",
        json={"status": "resolved"},
    )
    assert invalid.status_code == 409
    reviewed = client.patch(
        f"/api/handoffs/{handoff_id}",
        json={"status": "reviewed", "reviewer_note": "Synthetic review complete."},
    )
    assert reviewed.status_code == 200
    resolved = client.patch(
        f"/api/handoffs/{handoff_id}",
        json={"status": "resolved"},
    )
    assert resolved.status_code == 200
    assert resolved.json()["handoff"]["status"] == "resolved"
    assert [event.action.split(";")[0] for event in APP_STATE.audit_events] == [
        "created",
        "status:reviewed",
        "status:resolved",
    ]


def test_handoff_list_filters_status() -> None:
    client.post("/api/chat", json={"message": "What exact price will I pay?"})
    response = client.get("/api/handoffs?status=open")
    assert response.status_code == 200
    assert len(response.json()["handoffs"]) == 1
