from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from backend.app.schemas.review import ReviewStatus


ReviewAction = Literal[
    "mark_viewed",
    "request_more_evidence",
    "confirm_assessment",
    "reject_assessment",
    "archive_event",
    "reopen_review",
]


class ReviewStateDTO(BaseModel):
    event_id: str
    current_status: ReviewStatus
    assigned_engineer: str | None = None
    updated_at: datetime
    created_at: datetime


class ReviewActionCreateDTO(BaseModel):
    action: ReviewAction
    target_status: ReviewStatus | None = None
    summary: str = ""
    assigned_engineer: str | None = None


class ReviewTimelineDTO(BaseModel):
    timeline_id: str
    event_id: str
    event_type: str
    from_status: ReviewStatus | None = None
    to_status: ReviewStatus | None = None
    summary: str
    created_at: datetime


CaseStatus = Literal["draft", "active", "archived"]
CandidateReportStatus = Literal["draft", "reviewed", "rejected"]


class CaseBaseEntryDTO(BaseModel):
    case_id: str
    source_event_id: str
    source_report_id: str
    anomaly_type: str
    machine_id: str
    component_id: str
    review_status: ReviewStatus
    title: str
    symptom_summary: str
    confirmed_cause: str = ""
    final_action: str = ""
    evidence_refs: list[str]
    applicability_notes: str = ""
    case_status: CaseStatus = "draft"
    created_at: datetime
    updated_at: datetime


class CaseBaseEntryUpdateDTO(BaseModel):
    title: str | None = None
    confirmed_cause: str | None = None
    final_action: str | None = None
    applicability_notes: str | None = None
    case_status: CaseStatus | None = None


class SimilarCaseDTO(BaseModel):
    case_id: str
    source_event_id: str
    title: str
    anomaly_type: str
    machine_id: str
    component_id: str
    case_status: CaseStatus
    score: int
    match_reasons: list[str]
    confirmed_cause: str = ""
    final_action: str = ""
    updated_at: datetime


class CandidateExportRecordDTO(BaseModel):
    export_id: str
    candidate_report_id: str
    event_id: str
    export_format: str
    export_scope: str
    sanitized: bool
    exported_at: datetime


class CandidateReportDTO(BaseModel):
    candidate_report_id: str
    event_id: str
    source_report_id: str
    generator_name: str
    title: str
    summary: str
    evidence_refs: list[str]
    missing_information: list[str]
    safety_notes: list[str]
    candidate_status: CandidateReportStatus = "draft"
    created_at: datetime
    provider_mode: str | None = None
    provider_status: str | None = None
    fallback_used: bool | None = None
    provider_audit_id: str | None = None
    quality_usefulness: str | None = None
    evidence_alignment: str | None = None
    missing_or_wrong_points: str = ""
    engineer_notes: str = ""
    reviewed_at: datetime | None = None
    export_records: list[CandidateExportRecordDTO] = Field(default_factory=list)


class CandidateReportUpdateDTO(BaseModel):
    candidate_status: CandidateReportStatus
    quality_usefulness: str | None = None
    evidence_alignment: str | None = None
    missing_or_wrong_points: str = ""
    engineer_notes: str = ""
