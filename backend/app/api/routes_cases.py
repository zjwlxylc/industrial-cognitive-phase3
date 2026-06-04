from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.api.deps import review_state_service
from backend.app.schemas.review_state import CaseBaseEntryDTO, CaseBaseEntryUpdateDTO, SimilarCaseDTO


router = APIRouter()


@router.get("/cases", response_model=list[CaseBaseEntryDTO])
def list_cases() -> list[CaseBaseEntryDTO]:
    return review_state_service().list_cases()


@router.get("/events/{event_id}/similar-cases", response_model=list[SimilarCaseDTO])
def list_similar_cases(event_id: str) -> list[SimilarCaseDTO]:
    try:
        return review_state_service().list_similar_cases(event_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None


@router.get("/cases/{case_id}", response_model=CaseBaseEntryDTO)
def get_case(case_id: str) -> CaseBaseEntryDTO:
    case = review_state_service().get_case(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@router.post("/events/{event_id}/case-draft", response_model=CaseBaseEntryDTO)
def create_case_draft(event_id: str) -> CaseBaseEntryDTO:
    try:
        return review_state_service().create_case_draft(event_id)
    except FileExistsError:
        raise HTTPException(status_code=409, detail="Case draft already exists") from None
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None


@router.patch("/cases/{case_id}", response_model=CaseBaseEntryDTO)
def update_case(case_id: str, payload: CaseBaseEntryUpdateDTO) -> CaseBaseEntryDTO:
    case = review_state_service().update_case(case_id, payload)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case
