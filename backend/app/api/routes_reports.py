from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend.app.api.deps import review_service
from backend.app.schemas.review import AgentFindingDTO, EvidenceDTO, ReportDTO


router = APIRouter()


@router.get("/events/{event_id}/report", response_model=ReportDTO)
def get_report(event_id: str) -> ReportDTO:
    report = review_service().get_report(event_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.get("/events/{event_id}/evidence", response_model=list[EvidenceDTO])
def get_evidence(event_id: str) -> list[EvidenceDTO]:
    evidence = review_service().get_evidence(event_id)
    if evidence is None:
        raise HTTPException(status_code=404, detail="Evidence not found")
    return evidence


@router.get("/events/{event_id}/agent-findings", response_model=list[AgentFindingDTO])
def get_agent_findings(event_id: str) -> list[AgentFindingDTO]:
    findings = review_service().get_agent_findings(event_id)
    if findings is None:
        raise HTTPException(status_code=404, detail="Agent findings not found")
    return findings


@router.get("/events/{event_id}/report-file/{file_format}")
def download_report(event_id: str, file_format: str) -> FileResponse:
    if file_format not in {"md", "json"}:
        raise HTTPException(status_code=404, detail="Unsupported report format")
    path = review_service().report_file(event_id, file_format)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Report file not found")
    media_type = "text/markdown; charset=utf-8" if file_format == "md" else "application/json"
    return FileResponse(path, media_type=media_type, filename=path.name)
