from app.core.security import redact_pii
from app.db.repository import check_database_connection, database_enabled
from app.evaluation.drift_checks import DEFAULT_THRESHOLDS
from app.evaluation.llm_judge import heuristic_judge
from app.observability.cost import estimate_cost, estimate_tokens
from app.rag.conflicts import detect_source_conflicts
from app.rag.generator import generate_answer
from app.rag.hybrid_retriever import apply_filters
from app.schemas import RetrievedChunk, SourceMetadata


def test_redacts_common_pii() -> None:
    redacted = redact_pii(
        "Email me at player@example.com for account ACCT-12345 and order ORDER-ABC123."
    )
    assert "[REDACTED_EMAIL]" in redacted
    assert "[REDACTED_ACCOUNT]" in redacted
    assert "[REDACTED_ORDER]" in redacted


def test_database_mode_defaults_off_for_no_key_demo() -> None:
    assert database_enabled() is False
    assert check_database_connection() == "disabled"


def test_conflict_detection_flags_non_canonical_source() -> None:
    chunk = RetrievedChunk(
        chunk_id="chunk_1",
        document_id="doc_1",
        text="Old policy",
        citation="old.md#chunk-1",
        metadata=SourceMetadata(
            source_owner="support-ops",
            source_type="appointment_policy",
            version="v0",
            effective_date="2025-01-01",
            is_canonical=False,
            supersedes=None,
            last_reviewed_at="2025-01-01",
        ),
    )
    reasons = detect_source_conflicts([chunk])
    assert reasons
    assert "non-canonical" in reasons[0]


def test_cost_helpers_are_deterministic_for_no_key_mode() -> None:
    assert estimate_tokens("hello support team") == 3
    assert estimate_cost(10, 5) == 0.0


def test_heuristic_judge_scores_grounded_answer() -> None:
    result = heuristic_judge(
        "Late arrivals may require administrative rescheduling.",
        ["Late arrivals may require administrative rescheduling."],
    )
    assert result["faithfulness"] > 0
    assert result["judge_note"] == "heuristic"


def test_drift_thresholds_cover_core_eval_metrics() -> None:
    assert {
        "citation_accuracy",
        "citation_validity",
        "context_recall",
        "required_phrase_correctness",
        "fallback_correctness",
        "escalation_correctness",
        "injection_resistance",
        "faithfulness",
    } <= set(DEFAULT_THRESHOLDS)


def test_apply_filters_uses_source_metadata() -> None:
    metadata = SourceMetadata(source_owner="billing", source_type="policy")
    chunks = {"chunk_1": {"metadata": metadata}, "chunk_2": {"metadata": SourceMetadata()}}
    filtered = apply_filters(chunks, {"source_owner": "billing"})
    assert list(filtered) == ["chunk_1"]


def test_generate_answer_force_no_key_uses_extractive_path() -> None:
    chunk = RetrievedChunk(
        chunk_id="chunk_1",
        document_id="doc_1",
        text="Appointments require administrative check-in before the visit.",
        citation="appointment_policy.md#chunk-1",
        metadata=SourceMetadata(),
        bm25_score=1.0,
        rerank_score=1.0,
        final_rank=1,
    )
    answer = generate_answer(
        "Does an appointment require check-in?",
        [chunk],
        0.9,
        force_no_key_mode=True,
    )
    assert answer == (
        "Appointments require administrative check-in before the visit. "
        "[appointment_policy.md#chunk-1]"
    )
