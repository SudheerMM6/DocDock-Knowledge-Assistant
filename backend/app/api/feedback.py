from datetime import UTC, datetime

from fastapi import APIRouter

from app.core.state import APP_STATE, make_id
from app.db.repository import persist_feedback
from app.schemas import (
    FeedbackCreateResponse,
    FeedbackListResponse,
    FeedbackRecord,
    FeedbackRequest,
)

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackCreateResponse)
def create_feedback(request: FeedbackRequest) -> FeedbackCreateResponse:
    feedback_id = make_id("feedback")
    record = FeedbackRecord(
        id=feedback_id,
        created_at=datetime.now(UTC),
        **request.model_dump(),
    )
    APP_STATE.feedback[feedback_id] = record
    persist_feedback(record)
    return FeedbackCreateResponse(feedback_id=feedback_id, stored=True)


@router.get("", response_model=FeedbackListResponse)
def list_feedback(
    rating: str | None = None,
    issue_category: str | None = None,
    since: str | None = None,
) -> FeedbackListResponse:
    records = list(APP_STATE.feedback.values())
    if rating:
        records = [record for record in records if record.rating == rating]
    if issue_category:
        records = [record for record in records if record.issue_category == issue_category]
    return FeedbackListResponse(feedback=records)
