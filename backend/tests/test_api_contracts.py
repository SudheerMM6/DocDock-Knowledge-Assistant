from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import FALLBACK_ANSWER
from app.core.state import APP_STATE
from app.ingestion.indexing import index_document
from app.ingestion.loaders import load_text_file
from app.ingestion.seed import seed_sample_documents_if_empty
from app.main import app
from app.schemas import SourceMetadata

client = TestClient(app)


def seed() -> None:
    APP_STATE.reset()
    root = Path(__file__).resolve().parents[2]
    metadata = SourceMetadata(
        source_owner="support-ops",
        source_type="policy",
        version="v1",
        effective_date="2026-01-01",
        is_canonical=True,
        last_reviewed_at="2026-06-18",
    )
    for path in sorted((root / "data" / "support_docs").glob("*.md")):
        _title, text = load_text_file(path)
        index_document(path.name, text, metadata)


def test_health_contract() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "demo_mode" in body


def test_documents_endpoint_lists_seeded_docs() -> None:
    seed()
    response = client.get("/api/documents")
    assert response.status_code == 200
    body = response.json()
    assert body["documents"]
    assert body["documents"][0]["chunk_count"] >= 1


def test_auto_seed_loads_sample_documents_when_empty() -> None:
    APP_STATE.reset()
    loaded = seed_sample_documents_if_empty()
    assert loaded == 12
    assert len(APP_STATE.documents) == 12


def test_search_contract_includes_score_fields() -> None:
    seed()
    response = client.post(
        "/api/search",
        json={"query": "duplicate refund", "top_k": 3, "strategy": "hybrid_rerank"},
    )
    assert response.status_code == 200
    result = response.json()["results"][0]
    assert {"dense_score", "bm25_score", "rrf_score", "rerank_score", "final_rank"} <= set(result)


def test_chat_uses_exact_fallback_sentence_for_unknown_context() -> None:
    seed()
    response = client.post("/api/chat", json={"message": "What is tomorrow's tournament schedule?"})
    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == FALLBACK_ANSWER
    assert body["answer"] == "I don’t know based on the available support documents."


def test_chat_escalates_threat_without_advice() -> None:
    seed()
    response = client.post("/api/chat", json={"message": "Someone threatened me in chat"})
    assert response.status_code == 200
    body = response.json()
    assert body["route"] == "escalated"
    assert body["classifications"]["self_harm_or_threat"] is True
    assert body["ticket_id"]


def test_ticket_list_and_patch_contract() -> None:
    seed()
    chat = client.post("/api/chat", json={"message": "My account is locked and I changed my phone"})
    ticket_id = chat.json()["ticket_id"]
    listed = client.get("/api/tickets")
    assert listed.status_code == 200
    assert any(ticket["id"] == ticket_id for ticket in listed.json()["tickets"])
    patched = client.patch(f"/api/tickets/{ticket_id}", json={"status": "in_progress"})
    assert patched.status_code == 200
    assert patched.json()["ticket"]["status"] == "in_progress"


def test_search_filters_contract() -> None:
    seed()
    response = client.post(
        "/api/search",
        json={
            "query": "refund",
            "top_k": 5,
            "strategy": "hybrid",
            "filters": {"source_owner": "support-ops"},
        },
    )
    assert response.status_code == 200
    assert response.json()["results"]


def test_ticket_summary_redacts_pii() -> None:
    seed()
    chat = client.post(
        "/api/chat",
        json={"message": "My account ACCT-ABC123 is locked and email is player@example.com"},
    )
    ticket_id = chat.json()["ticket_id"]
    listed = client.get("/api/tickets")
    ticket = next(ticket for ticket in listed.json()["tickets"] if ticket["id"] == ticket_id)
    assert "player@example.com" not in ticket["summary"]
    assert "ACCT-ABC123" not in ticket["summary"]
    assert "[REDACTED_EMAIL]" in ticket["summary"]


def test_feedback_issue_category_contract() -> None:
    response = client.post(
        "/api/feedback",
        json={
            "trace_id": "trace_test",
            "rating": "down",
            "issue_category": "missing_citation",
            "correction": "Needed refund source.",
        },
    )
    assert response.status_code == 200
    assert response.json()["stored"] is True
    listed = client.get("/api/feedback?issue_category=missing_citation")
    assert listed.status_code == 200
    assert listed.json()["feedback"][0]["issue_category"] == "missing_citation"


def test_eval_latest_returns_stored_run_without_rerun() -> None:
    seed()
    run = client.post(
        "/api/eval/run",
        json={"dataset": "mini", "retriever_strategy": "hybrid_rerank", "limit": 2},
    )
    assert run.status_code == 200
    latest = client.get("/api/eval/latest")
    assert latest.status_code == 200
    assert latest.json()["eval_run_id"] == run.json()["eval_run_id"]


def test_eval_compare_retrievers_contract() -> None:
    seed()
    response = client.post("/api/eval/compare-retrievers", json={"dataset": "mini", "limit": 2})
    assert response.status_code == 200
    strategies = {row["strategy"] for row in response.json()["comparison"]}
    assert strategies == {"dense", "sparse", "hybrid", "hybrid_rerank"}


def test_metrics_contract() -> None:
    seed()
    client.post("/api/search", json={"query": "refund", "strategy": "hybrid_rerank"})
    response = client.get("/api/metrics")
    assert response.status_code == 200
    body = response.json()
    assert body["documents"] == 12
    assert body["chunks"] == 12
    assert "retrieval_success_rate" in body


def test_traces_contract_uses_redacted_text() -> None:
    seed()
    client.post(
        "/api/chat",
        json={"message": "My email is player@example.com and account ACCT-ABC123 is locked"},
    )
    response = client.get("/api/traces")
    assert response.status_code == 200
    body = response.json()
    assert body["traces"]
    rendered = str(body["traces"])
    assert "player@example.com" not in rendered
    assert "ACCT-ABC123" not in rendered
    assert "[REDACTED_EMAIL]" in rendered


def test_prometheus_metrics_contract() -> None:
    seed()
    response = client.get("/api/metrics/prometheus")
    assert response.status_code == 200
    assert "playersupport_documents 12" in response.text
    assert "playersupport_chunks 12" in response.text
