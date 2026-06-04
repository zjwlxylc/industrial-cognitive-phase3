from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from backend.app.api.deps import review_state_service
from backend.app.schemas.provider import CandidateProviderRunDTO, ProviderStatusDTO
from backend.app.schemas.review_state import CandidateReportDTO
from backend.app.services.candidate_provider import ProviderUnavailableError
from backend.app.services.review_state_service import ManualSmokeLimitExceededError


router = APIRouter()


@router.get("/provider/status", response_model=ProviderStatusDTO)
def provider_status() -> ProviderStatusDTO:
    return review_state_service().provider_status()


@router.get("/events/{event_id}/provider-runs", response_model=list[CandidateProviderRunDTO])
def list_provider_runs(
    event_id: str,
    status: str | None = None,
    error_code: str | None = None,
    provider_name: str | None = None,
    limit: int | None = None,
) -> list[CandidateProviderRunDTO]:
    try:
        return review_state_service().list_provider_runs(
            event_id,
            status=status,
            error_code=error_code,
            provider_name=provider_name,
            limit=limit,
        )
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None


@router.get("/events/{event_id}/provider-runs/markdown")
def export_provider_runs_markdown(
    event_id: str,
    status: str | None = None,
    error_code: str | None = None,
    provider_name: str | None = None,
    limit: int | None = None,
) -> Response:
    try:
        content = review_state_service().provider_runs_markdown(
            event_id,
            status=status,
            error_code=error_code,
            provider_name=provider_name,
            limit=limit,
        )
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None
    return Response(
        content=content,
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{event_id}-provider-audit.md"',
        },
    )


@router.get("/candidate-reports/{candidate_report_id}/provider-run", response_model=CandidateProviderRunDTO)
def get_candidate_provider_run(candidate_report_id: str) -> CandidateProviderRunDTO:
    run = review_state_service().get_provider_run_by_candidate(candidate_report_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Provider run not found")
    return run


@router.post("/events/{event_id}/provider-smoke-test", response_model=CandidateReportDTO)
def run_manual_provider_smoke_test(event_id: str) -> CandidateReportDTO:
    try:
        return review_state_service().create_manual_provider_smoke_report(event_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None
    except ManualSmokeLimitExceededError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from None
    except ProviderUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from None
