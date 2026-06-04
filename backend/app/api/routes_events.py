from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.api.deps import review_service
from backend.app.schemas.review import EventDetailDTO, EventSummaryDTO, SnapshotDTO, TimeseriesDTO


router = APIRouter()


@router.get("/snapshot", response_model=SnapshotDTO)
def snapshot() -> SnapshotDTO:
    return review_service().snapshot()


@router.get("/events", response_model=list[EventSummaryDTO])
def list_events() -> list[EventSummaryDTO]:
    return review_service().list_events()


@router.get("/events/{event_id}", response_model=EventDetailDTO)
def get_event(event_id: str) -> EventDetailDTO:
    event = review_service().get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.get("/timeseries", response_model=TimeseriesDTO)
def get_timeseries() -> TimeseriesDTO:
    return review_service().get_timeseries()
