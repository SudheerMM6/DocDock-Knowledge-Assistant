from fastapi import APIRouter, HTTPException

from app.copilot import latest_eval_summary
from app.evaluation.ablation import compare_retrievers
from app.evaluation.regression_runner import run_eval
from app.schemas import (
    EvalRunRequest,
    EvalRunResponse,
    EvalRunSummary,
    RetrieverComparisonRequest,
    RetrieverComparisonResponse,
)

router = APIRouter(prefix="/api/eval", tags=["eval"])


@router.post("/run", response_model=EvalRunResponse)
def run_evaluation(request: EvalRunRequest) -> EvalRunResponse:
    run = run_eval(request)
    return EvalRunResponse(**run)


@router.get("/latest", response_model=EvalRunSummary)
def latest_eval() -> EvalRunSummary:
    latest = latest_eval_summary()
    if latest is None:
        raise HTTPException(status_code=404, detail="no eval runs found")
    return EvalRunSummary(**latest)


@router.post("/compare-retrievers", response_model=RetrieverComparisonResponse)
def compare(request: RetrieverComparisonRequest) -> RetrieverComparisonResponse:
    return RetrieverComparisonResponse(
        comparison=compare_retrievers(request.dataset, request.limit)
    )
