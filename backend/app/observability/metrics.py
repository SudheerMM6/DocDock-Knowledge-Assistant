from __future__ import annotations

from app.core.state import APP_STATE
from app.db.repository import persist_metric_snapshot
from app.schemas import MetricsResponse


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(round((len(ordered) - 1) * p)))
    return round(ordered[idx], 2)


def build_metrics_payload() -> MetricsResponse:
    latest_eval = APP_STATE.eval_runs[-1]["scores"] if APP_STATE.eval_runs else {}
    eval_pass_rate = float(latest_eval.get("faithfulness", 0.0)) if latest_eval else 0.0
    payload = MetricsResponse(
        documents=len(APP_STATE.documents),
        chunks=len(APP_STATE.chunks),
        retrieval_success_rate=round(
            APP_STATE.search_success_count / max(APP_STATE.search_count, 1), 4
        ),
        fallback_rate=round(APP_STATE.fallback_count / max(APP_STATE.chat_count, 1), 4),
        escalation_count=len(APP_STATE.tickets),
        eval_pass_rate=eval_pass_rate,
        p50_latency_ms=percentile(APP_STATE.latencies_ms, 0.5),
        p95_latency_ms=percentile(APP_STATE.latencies_ms, 0.95),
        estimated_cost=round(APP_STATE.estimated_cost_total, 6),
        error_rate=round(
            APP_STATE.error_count / max(APP_STATE.chat_count + APP_STATE.search_count, 1),
            4,
        ),
    )
    persist_metric_snapshot(payload.model_dump())
    return payload


def prometheus_lines(payload: MetricsResponse) -> str:
    values = payload.model_dump()
    lines = [
        "# HELP playersupport_documents Number of indexed support documents.",
        "# TYPE playersupport_documents gauge",
        f"playersupport_documents {values['documents']}",
        "# HELP playersupport_chunks Number of indexed support chunks.",
        "# TYPE playersupport_chunks gauge",
        f"playersupport_chunks {values['chunks']}",
        "# HELP playersupport_retrieval_success_rate Retrieval success ratio.",
        "# TYPE playersupport_retrieval_success_rate gauge",
        f"playersupport_retrieval_success_rate {values['retrieval_success_rate']}",
        "# HELP playersupport_fallback_rate Chat fallback ratio.",
        "# TYPE playersupport_fallback_rate gauge",
        f"playersupport_fallback_rate {values['fallback_rate']}",
        "# HELP playersupport_escalation_count Escalation ticket count.",
        "# TYPE playersupport_escalation_count gauge",
        f"playersupport_escalation_count {values['escalation_count']}",
        "# HELP playersupport_eval_pass_rate Latest eval pass proxy.",
        "# TYPE playersupport_eval_pass_rate gauge",
        f"playersupport_eval_pass_rate {values['eval_pass_rate']}",
        "# HELP playersupport_p95_latency_ms p95 API latency in milliseconds.",
        "# TYPE playersupport_p95_latency_ms gauge",
        f"playersupport_p95_latency_ms {values['p95_latency_ms']}",
        "# HELP playersupport_error_rate API error ratio.",
        "# TYPE playersupport_error_rate gauge",
        f"playersupport_error_rate {values['error_rate']}",
    ]
    return "\n".join(lines) + "\n"
