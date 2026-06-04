from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from backend.app.api.deps import review_state_service
from backend.app.schemas.review_state import CandidateReportDTO, CandidateReportUpdateDTO
from backend.app.services.candidate_provider import ProviderUnavailableError


router = APIRouter()


@router.get("/events/{event_id}/candidate-reports", response_model=list[CandidateReportDTO])
def list_candidate_reports(event_id: str) -> list[CandidateReportDTO]:
    try:
        return review_state_service().list_candidate_reports(event_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None


@router.post("/events/{event_id}/candidate-report", response_model=CandidateReportDTO)
def create_candidate_report(event_id: str) -> CandidateReportDTO:
    try:
        return review_state_service().create_candidate_report(event_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Event not found") from None
    except ProviderUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from None


@router.patch("/candidate-reports/{candidate_report_id}", response_model=CandidateReportDTO)
def update_candidate_report(
    candidate_report_id: str,
    payload: CandidateReportUpdateDTO,
) -> CandidateReportDTO:
    try:
        report = review_state_service().update_candidate_report(candidate_report_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    if report is None:
        raise HTTPException(status_code=404, detail="Candidate report not found")
    return report


@router.get("/candidate-reports/{candidate_report_id}/markdown")
def download_candidate_report_markdown(candidate_report_id: str) -> Response:
    service = review_state_service()
    report = service.get_candidate_report(candidate_report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Candidate report not found")
    report = service.record_candidate_markdown_export(candidate_report_id) or report
    return Response(
        content=_candidate_report_markdown(report),
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{report.candidate_report_id}.md"',
        },
    )


def _candidate_report_markdown(report: CandidateReportDTO) -> str:
    return "\n\n".join(
        [
            f"# {report.title}",
            "\n".join(
                [
                    f"- Candidate report ID: `{report.candidate_report_id}`",
                    f"- Event ID: `{report.event_id}`",
                    f"- Source report ID: `{report.source_report_id}`",
                    f"- Generator: `{report.generator_name}`",
                    f"- Status: `{report.candidate_status}`",
                    f"- Created at: `{report.created_at.isoformat()}`",
                ]
            ),
            f"## Summary\n\n{report.summary}",
            f"## Evidence References\n\n{_markdown_list(report.evidence_refs)}",
            f"## Missing Information\n\n{_markdown_list(report.missing_information)}",
            f"## Safety Notes\n\n{_markdown_list(report.safety_notes)}",
            "## Engineer Candidate Review\n\n" + "\n".join(
                [
                    f"- Quality usefulness: `{report.quality_usefulness or 'not recorded'}`",
                    f"- Evidence alignment: `{report.evidence_alignment or 'not recorded'}`",
                    f"- Missing or wrong points: {_markdown_text(report.missing_or_wrong_points or 'None recorded.')}",
                    f"- Engineer notes: {_markdown_text(report.engineer_notes or 'None recorded.')}",
                    f"- Reviewed at: `{report.reviewed_at.isoformat() if report.reviewed_at else 'not recorded'}`",
                ]
            ),
        ]
    ) + "\n"


def _markdown_list(items: list[str]) -> str:
    if not items:
        return "- None recorded."
    return "\n".join(f"- {item}" for item in items)


def _markdown_text(value: str) -> str:
    return value.replace("\r", " ").replace("\n", " ").strip()
