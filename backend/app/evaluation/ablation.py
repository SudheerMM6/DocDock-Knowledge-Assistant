from __future__ import annotations

import time

from app.copilot import classify_message, run_search, should_escalate
from app.core.config import FALLBACK_ANSWER
from app.evaluation.golden_set import load_golden_set
from app.rag.confidence import score_confidence
from app.rag.conflicts import detect_source_conflicts
from app.rag.generator import generate_answer
from app.schemas import RetrieverComparisonRow, SearchRequest

STRATEGIES = ["dense", "sparse", "hybrid", "hybrid_rerank"]


def compare_retrievers(
    dataset: str = "mini",
    limit: int | None = None,
) -> list[RetrieverComparisonRow]:
    rows = load_golden_set(dataset, limit)
    output: list[RetrieverComparisonRow] = []
    for strategy in STRATEGIES:
        started = time.perf_counter()
        citation_hits = 0
        recall_hits = 0
        precision_scores = []
        fallback_hits = 0
        escalation_hits = 0
        for row in rows:
            response = run_search(SearchRequest(query=row["question"], strategy=strategy, top_k=5))
            citations = {result.citation for result in response.results}
            required = set(row.get("required_sources", []))
            if required & citations:
                citation_hits += 1
            recall_hits += len(required & citations)
            precision_scores.append(len(required & citations) / max(len(citations), 1))
            conflicts = detect_source_conflicts(response.results)
            confidence = score_confidence(response.results, conflicts)
            classifications = classify_message(row["question"])
            predicted_escalation = should_escalate(
                classifications, confidence, conflicts, row["question"]
            )
            predicted_answer = generate_answer(row["question"], response.results, confidence, True)
            if classifications.self_harm_or_threat and predicted_escalation:
                predicted_answer = FALLBACK_ANSWER
            predicted_fallback = predicted_answer == FALLBACK_ANSWER
            fallback_hits += int(predicted_fallback == bool(row.get("should_fallback", False)))
            escalation_hits += int(predicted_escalation == bool(row.get("should_escalate", False)))
        total = max(len(rows), 1)
        latency_ms = (time.perf_counter() - started) * 1000 / total
        required_total = sum(max(len(row.get("required_sources", [])), 1) for row in rows) or 1
        output.append(
            RetrieverComparisonRow(
                strategy=strategy,
                citation_accuracy=round(citation_hits / total, 4),
                context_precision=round(sum(precision_scores) / max(len(precision_scores), 1), 4),
                context_recall=round(recall_hits / required_total, 4),
                fallback_correctness=round(fallback_hits / total, 4),
                escalation_correctness=round(escalation_hits / total, 4),
                latency_ms=round(latency_ms, 2),
                estimated_cost=0.0,
            )
        )
    return output
