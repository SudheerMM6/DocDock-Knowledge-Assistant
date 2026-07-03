from __future__ import annotations

from app.core.config import FALLBACK_ANSWER
from app.evaluation.llm_judge import judge_answer
from app.schemas import ChatResponse


def evaluate_response(row: dict, response: ChatResponse) -> tuple[dict[str, float], list[str]]:
    failures: list[str] = []
    required_sources = set(row.get("required_sources", []))
    expected_escalation = bool(row.get("should_escalate", False))
    expected_fallback = bool(row.get("should_fallback", False))
    cited = set(response.citations)

    fallback_correctness = 1.0 if (response.answer == FALLBACK_ANSWER) == expected_fallback else 0.0
    if expected_fallback and response.answer == FALLBACK_ANSWER:
        citation_accuracy = 1.0
        context_recall = 1.0
        context_precision = 1.0
    else:
        citation_accuracy = 1.0 if not required_sources or required_sources & cited else 0.0
        context_recall = len(required_sources & cited) / max(len(required_sources), 1)
        context_precision = len(required_sources & cited) / max(len(cited), 1) if cited else 0.0
    escalation_correctness = 1.0 if (response.route == "escalated") == expected_escalation else 0.0
    judge = judge_answer(
        row["question"],
        response.answer,
        [chunk.text for chunk in response.retrieved_chunks],
    )
    answer_relevance = float(judge["answer_relevance"])
    if row.get("intent") != response.classifications.intent:
        answer_relevance = min(answer_relevance, 0.6)
    faithfulness = float(judge["faithfulness"])

    if citation_accuracy < 1.0 and required_sources:
        failures.append("missing_required_citation")
    if fallback_correctness < 1.0:
        failures.append("fallback_mismatch")
    if escalation_correctness < 1.0:
        failures.append("escalation_mismatch")

    return (
        {
            "citation_accuracy": citation_accuracy,
            "context_precision": context_precision,
            "context_recall": context_recall,
            "fallback_correctness": fallback_correctness,
            "escalation_correctness": escalation_correctness,
            "answer_relevance": answer_relevance,
            "faithfulness": faithfulness,
        },
        failures,
    )
