from fastapi import APIRouter, Response

from app.observability.metrics import build_metrics_payload, prometheus_lines
from app.schemas import MetricsResponse

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("", response_model=MetricsResponse)
def metrics() -> MetricsResponse:
    return build_metrics_payload()


@router.get("/prometheus")
def prometheus_metrics() -> Response:
    return Response(
        content=prometheus_lines(build_metrics_payload()),
        media_type="text/plain; version=0.0.4",
    )
