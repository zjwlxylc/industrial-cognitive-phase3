from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


ReviewStatus = Literal["unreviewed", "viewed", "needs_more_evidence", "confirmed", "rejected", "archived"]


class TimeRangeDTO(BaseModel):
    start: datetime
    end: datetime


class EventSummaryDTO(BaseModel):
    event_id: str
    machine_id: str
    component_id: str
    event_type: str
    state: str
    severity: str
    confidence: float
    time_range: TimeRangeDTO
    feature_summary: str
    review_status: ReviewStatus = "unreviewed"


class FeatureDTO(BaseModel):
    feature_id: str
    name: str
    value: float
    unit: str
    description: str


class EventDetailDTO(EventSummaryDTO):
    detected_by: list[str]
    features: list[FeatureDTO]
    raw_data_refs: list[str]


class EvidenceDTO(BaseModel):
    evidence_id: str
    source_type: str
    title: str
    content_summary: str
    source_path: str
    relevance_score: float


class AgentFindingDTO(BaseModel):
    agent_name: str
    finding_type: str
    summary: str
    confidence: float
    evidence_ids: list[str]
    missing_information: list[str] = Field(default_factory=list)
    recommended_next_steps: list[str] = Field(default_factory=list)


class ReportDTO(BaseModel):
    report_id: str
    event_id: str
    machine_id: str
    generated_at: datetime
    risk_level: str
    requires_human_confirmation: bool
    executive_summary: str
    key_observations: list[str]
    possible_causes: list[dict[str, Any]]
    recommended_actions: list[dict[str, Any]]
    blocked_actions: list[str]
    safety_review_result: dict[str, Any]


class TimeseriesDTO(BaseModel):
    source_name: str
    sensor_units: dict[str, str]
    rows: list[dict[str, Any]]


class FeedbackCreateDTO(BaseModel):
    event_id: str
    report_id: str
    review_status: ReviewStatus = "needs_more_evidence"
    is_ai_assessment_correct: bool | None = None
    actual_cause: str = ""
    final_action: str = ""
    should_add_to_case_base: bool = False
    engineer_notes: str = ""
    human_confirmation: bool = False


class FeedbackRecordDTO(FeedbackCreateDTO):
    feedback_id: str
    created_at: datetime


class SnapshotDTO(BaseModel):
    app_name: str
    fixture_id: str
    safety_boundary: list[str]
    events: list[EventSummaryDTO]
    llm_trace: dict[str, Any]
