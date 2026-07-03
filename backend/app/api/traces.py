from __future__ import annotations

from fastapi import APIRouter

from app.core.state import APP_STATE
from app.schemas import TraceRecord, TracesResponse

router = APIRouter(prefix="/api/traces", tags=["traces"])


@router.get("", response_model=TracesResponse)
def list_traces(limit: int = 50) -> TracesResponse:
    traces = []
    for event in reversed(APP_STATE.traces[-limit:]):
        traces.append(
            TraceRecord(
                trace_id=str(event.get("trace_id", "")),
                route=str(event.get("route")) if event.get("route") else None,
                created_at=str(event.get("created_at")) if event.get("created_at") else None,
                redacted_user_text=str(event.get("user_text")) if event.get("user_text") else None,
                raw_text_enabled=bool(event.get("raw_text_enabled", False)),
                prompt_versions=event.get("prompt_versions"),
                retrieved_chunk_ids=event.get("retrieved_chunk_ids"),
                confidence=event.get("confidence"),
                estimated_input_tokens=event.get("estimated_input_tokens"),
                estimated_output_tokens=event.get("estimated_output_tokens"),
                estimated_cost=event.get("estimated_cost"),
                result_count=event.get("result_count"),
                route_outcome=str(event.get("route")) if event.get("route") else None,
                error=str(event.get("error")) if event.get("error") else None,
            )
        )
    return TracesResponse(traces=traces)
