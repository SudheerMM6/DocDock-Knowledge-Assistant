from fastapi import APIRouter, HTTPException

from app.core.state import APP_STATE
from app.handoff.service import InvalidHandoffTransition, transition_handoff
from app.schemas import (
    HandoffListResponse,
    HandoffResponse,
    HandoffUpdateRequest,
)

router = APIRouter(prefix="/api/handoffs", tags=["handoffs"])


@router.get("", response_model=HandoffListResponse)
def list_handoffs(status: str | None = None) -> HandoffListResponse:
    handoffs = list(APP_STATE.handoffs.values())
    if status:
        handoffs = [handoff for handoff in handoffs if handoff.status == status]
    return HandoffListResponse(handoffs=handoffs)


@router.patch("/{handoff_id}", response_model=HandoffResponse)
def update_handoff(
    handoff_id: str,
    request: HandoffUpdateRequest,
) -> HandoffResponse:
    if handoff_id not in APP_STATE.handoffs:
        raise HTTPException(status_code=404, detail="handoff not found")
    try:
        handoff = transition_handoff(
            handoff_id,
            request.status,
            request.reviewer_note,
        )
    except InvalidHandoffTransition as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return HandoffResponse(handoff=handoff)
