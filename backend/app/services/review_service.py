from __future__ import annotations

from pathlib import Path

from backend.app.adapters.poc_fixture_adapter import PocFixtureAdapter
from backend.app.schemas.review import (
    AgentFindingDTO,
    EventDetailDTO,
    EventSummaryDTO,
    EvidenceDTO,
    ReportDTO,
    SnapshotDTO,
    TimeseriesDTO,
)
from backend.app.services.review_state_service import ReviewStateService


SAFETY_BOUNDARY = [
    "不接真实 CNC/PLC/SCADA",
    "不做自动停机",
    "不自动修改加工参数",
    "不接 OPC-UA/MQTT",
    "不接 MES/ERP/CMMS",
    "不引入复杂工单系统",
    "不引入复杂权限系统",
    "暂不引入 LangGraph",
    "LLM 不参与确定性异常检测或最终安全审查",
]


class ReviewService:
    def __init__(self, fixture_root: Path, review_state_service: ReviewStateService):
        self.adapter = PocFixtureAdapter(fixture_root)
        self.review_state_service = review_state_service

    def snapshot(self) -> SnapshotDTO:
        return SnapshotDTO(
            app_name="industrial-cognitive-mvp",
            fixture_id="current_snapshot",
            safety_boundary=SAFETY_BOUNDARY,
            events=self.list_events(),
            llm_trace=self.adapter.load_llm_trace(),
        )

    def list_events(self) -> list[EventSummaryDTO]:
        status_by_event = self.review_state_service.status_by_event()
        return [self._event_summary(event, status_by_event.get(event["event_id"], "unreviewed")) for event in self.adapter.load_events()]

    def get_event(self, event_id: str) -> EventDetailDTO | None:
        status_by_event = self.review_state_service.status_by_event()
        for event in self.adapter.load_events():
            if event["event_id"] == event_id:
                summary = self._event_summary(event, status_by_event.get(event_id, "unreviewed"))
                return EventDetailDTO(
                    **summary.model_dump(),
                    detected_by=event.get("detected_by", []),
                    features=event.get("features", []),
                    raw_data_refs=event.get("raw_data_refs", []),
                )
        return None

    def get_report(self, event_id: str) -> ReportDTO | None:
        report = self._report_raw(event_id)
        if not report:
            return None
        return ReportDTO(
            report_id=report["report_id"],
            event_id=report["event_id"],
            machine_id=report["machine_id"],
            generated_at=report["generated_at"],
            risk_level=report["risk_level"],
            requires_human_confirmation=report["requires_human_confirmation"],
            executive_summary=report["executive_summary"],
            key_observations=report.get("key_observations", []),
            possible_causes=report.get("possible_causes", []),
            recommended_actions=report.get("recommended_actions", []),
            blocked_actions=report.get("blocked_actions", []),
            safety_review_result=report.get("safety_review_result", {}),
        )

    def get_evidence(self, event_id: str) -> list[EvidenceDTO] | None:
        report = self._report_raw(event_id)
        if not report:
            return None
        return [EvidenceDTO(**item) for item in report.get("evidence", [])]

    def get_agent_findings(self, event_id: str) -> list[AgentFindingDTO] | None:
        report = self._report_raw(event_id)
        if not report:
            return None
        return [AgentFindingDTO(**item) for item in report.get("agent_findings", [])]

    def get_timeseries(self) -> TimeseriesDTO:
        return TimeseriesDTO(**self.adapter.load_timeseries())

    def report_file(self, event_id: str, file_format: str) -> Path:
        return self.adapter.report_file(event_id, file_format)

    def _report_raw(self, event_id: str) -> dict | None:
        for report in self.adapter.load_reports():
            if report["event_id"] == event_id:
                return report
        return None

    def _event_summary(self, event: dict, review_status: str) -> EventSummaryDTO:
        features = event.get("features", [])
        feature_summary = "；".join(item.get("description", "") for item in features) or event["event_type"]
        return EventSummaryDTO(
            event_id=event["event_id"],
            machine_id=event["machine_id"],
            component_id=event["component_id"],
            event_type=event["event_type"],
            state=event["state"],
            severity=event["severity"],
            confidence=event["confidence"],
            time_range=event["time_range"],
            feature_summary=feature_summary,
            review_status=_normalize_review_status(review_status),
        )


def _normalize_review_status(value: str | None) -> str:
    mapping = {
        "needs_follow_up": "needs_more_evidence",
        "partially_correct": "needs_more_evidence",
        "confirmed": "confirmed",
        "rejected": "rejected",
        "archived": "archived",
        "viewed": "viewed",
        "unreviewed": "unreviewed",
    }
    return mapping.get(value or "unreviewed", "unreviewed")
