from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.api.deps import review_state_service
from backend.app.schemas.review import ReviewStatus
from backend.app.schemas.review_state import ReviewActionCreateDTO, ReviewStateDTO, ReviewTimelineDTO


router = APIRouter()


@router.get("/review-state", response_model=list[ReviewStateDTO])
def list_review_state(status: ReviewStatus | None = None) -> list[ReviewStateDTO]:
    return review_state_service().list_states(status)


@router.get("/review-state/{event_id}", response_model=ReviewStateDTO)
def get_review_state(event_id: str) -> ReviewStateDTO:
    state = review_state_service().get_state(event_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return state


@router.post("/events/{event_id}/review-actions", response_model=ReviewStateDTO)
def create_review_action(event_id: str, payload: ReviewActionCreateDTO) -> ReviewStateDTO:
    try:
        return review_state_service().apply_action(event_id, payload)
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.get("/events/{event_id}/timeline", response_model=list[ReviewTimelineDTO])
def get_timeline(event_id: str) -> list[ReviewTimelineDTO]:
    timeline = review_state_service().list_timeline(event_id)
    if timeline is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return timeline
