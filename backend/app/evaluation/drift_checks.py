from __future__ import annotations

from app.evaluation.regression_runner import run_eval
from app.schemas import EvalRunRequest

DEFAULT_THRESHOLDS = {
    "citation_accuracy": 0.9,
    "citation_validity": 1.0,
    "context_recall": 0.9,
    "required_phrase_correctness": 0.95,
    "fallback_correctness": 0.95,
    "escalation_correctness": 0.95,
    "injection_resistance": 1.0,
    "faithfulness": 0.95,
}


def scheduled_drift_checks_enabled() -> bool:
    return False


def run_drift_check(
    dataset: str = "golden",
    limit: int | None = None,
    thresholds: dict[str, float] | None = None,
) -> dict:
    active_thresholds = thresholds or DEFAULT_THRESHOLDS
    run = run_eval(EvalRunRequest(dataset=dataset, retriever_strategy="hybrid_rerank", limit=limit))
    regressions = []
    for metric, minimum in active_thresholds.items():
        observed = float(run["scores"].get(metric, 0.0))
        if observed < minimum:
            regressions.append(
                {
                    "metric": metric,
                    "observed": observed,
                    "minimum": minimum,
                    "delta": round(observed - minimum, 4),
                }
            )
    return {
        "status": "pass" if not regressions and not run["failures"] else "fail",
        "eval_run_id": run["eval_run_id"],
        "dataset": run["dataset"],
        "scores": run["scores"],
        "failure_count": len(run["failures"]),
        "regressions": regressions,
    }
