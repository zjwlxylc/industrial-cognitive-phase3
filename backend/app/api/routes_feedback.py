from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.api.deps import feedback_service
from backend.app.schemas.review import FeedbackCreateDTO, FeedbackRecordDTO


router = APIRouter()


@router.get("/feedback", response_model=list[FeedbackRecordDTO])
def list_feedback(event_id: str | None = None) -> list[FeedbackRecordDTO]:
    return feedback_service().list_feedback(event_id)


@router.post("/feedback", response_model=FeedbackRecordDTO)
def create_feedback(payload: FeedbackCreateDTO) -> FeedbackRecordDTO:
    try:
        return feedback_service().append_feedback(payload)
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None
