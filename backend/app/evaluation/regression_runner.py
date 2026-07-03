from __future__ import annotations

import statistics

from app.copilot import record_eval_run, run_chat
from app.evaluation.evaluators import evaluate_response
from app.evaluation.golden_set import load_golden_set
from app.schemas import ChatRequest, EvalRunRequest


def run_eval(request: EvalRunRequest) -> dict:
    rows = load_golden_set(request.dataset, request.limit)
    all_scores: dict[str, list[float]] = {}
    failures: list[dict] = []
    for row in rows:
        response = run_chat(ChatRequest(message=row["question"], top_k=5))
        scores, row_failures = evaluate_response(row, response)
        for key, value in scores.items():
            all_scores.setdefault(key, []).append(value)
        if row_failures:
            failures.append({"question": row["question"], "failures": row_failures})
    averaged = {
        key: round(statistics.mean(values), 4) if values else 0.0
        for key, values in all_scores.items()
    }
    return record_eval_run(request.dataset, request.retriever_strategy, averaged, failures)
