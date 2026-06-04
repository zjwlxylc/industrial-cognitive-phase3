from __future__ import annotations

from backend.app.schemas.review import FeedbackCreateDTO, FeedbackRecordDTO
from backend.app.services.review_state_service import ReviewStateService


class FeedbackService:
    def __init__(self, review_state_service: ReviewStateService):
        self.review_state_service = review_state_service

    def list_feedback(self, event_id: str | None = None) -> list[FeedbackRecordDTO]:
        return self.review_state_service.list_feedback(event_id)

    def append_feedback(self, payload: FeedbackCreateDTO) -> FeedbackRecordDTO:
        return self.review_state_service.append_feedback(payload)
