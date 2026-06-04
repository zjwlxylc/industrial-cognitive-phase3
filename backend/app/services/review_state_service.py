from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from backend.app.adapters.poc_fixture_adapter import PocFixtureAdapter
from backend.app.adapters.sqlite_review_store import SQLiteReviewStore
from backend.app.schemas.provider import CandidateProviderRunDTO, ProviderStatusDTO
from backend.app.schemas.review import FeedbackCreateDTO, FeedbackRecordDTO, ReviewStatus
from backend.app.schemas.review_state import (
    CandidateReportDTO,
    CandidateReportUpdateDTO,
    CaseBaseEntryDTO,
    CaseBaseEntryUpdateDTO,
    ReviewActionCreateDTO,
    ReviewStateDTO,
    ReviewTimelineDTO,
    SimilarCaseDTO,
)
from backend.app.services.candidate_provider import (
    DETERMINISTIC_PROVIDER_NAME,
    MANDATORY_SAFETY_NOTE,
    CandidateProviderRequest,
    CandidateProviderResult,
    ProviderUnavailableError,
    fingerprint_payload,
    get_fake_provider,
    get_real_provider,
    load_candidate_provider_config,
    load_real_provider_settings,
    provider_error_code,
    supported_fake_provider_names,
    supported_real_provider_names,
    validate_provider_result,
)

DEFAULT_CANDIDATE_GENERATOR = DETERMINISTIC_PROVIDER_NAME
MANUAL_SMOKE_TRIGGER_SOURCE = "manual_smoke"
NORMAL_CANDIDATE_TRIGGER_SOURCE = "candidate_report"


class ManualSmokeLimitExceededError(RuntimeError):
    pass


VALID_STATUSES: set[str] = {
    "unreviewed",
    "viewed",
    "needs_more_evidence",
    "confirmed",
    "rejected",
    "archived",
}

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "unreviewed": {"viewed"},
    "viewed": {"needs_more_evidence", "confirmed", "rejected"},
    "needs_more_evidence": {"viewed", "confirmed", "rejected"},
    "confirmed": {"archived", "viewed"},
    "rejected": {"archived", "viewed"},
    "archived": {"viewed"},
}

ACTION_TARGETS: dict[str, tuple[ReviewStatus, str, str]] = {
    "mark_viewed": ("viewed", "event_viewed", "Engineer viewed the event and evidence."),
    "request_more_evidence": ("needs_more_evidence", "status_changed", "Engineer requested more evidence."),
    "confirm_assessment": ("confirmed", "human_confirmed", "Engineer confirmed the assessment."),
    "reject_assessment": ("rejected", "status_changed", "Engineer rejected the assessment."),
    "archive_event": ("archived", "archived", "Engineer archived the event."),
    "reopen_review": ("viewed", "review_reopened", "Engineer reopened the review."),
}


class ReviewStateService:
    def __init__(self, fixture_root: Path, db_path: Path):
        self.adapter = PocFixtureAdapter(fixture_root)
        self.store = SQLiteReviewStore(db_path)

    def list_states(self, status: ReviewStatus | None = None) -> list[ReviewStateDTO]:
        self._initialize()
        return self.store.list_states(status)

    def get_state(self, event_id: str) -> ReviewStateDTO | None:
        self._initialize()
        if not self._event_exists(event_id):
            return None
        return self.store.get_state(event_id)

    def apply_action(self, event_id: str, payload: ReviewActionCreateDTO) -> ReviewStateDTO:
        self._initialize()
        if not self._event_exists(event_id):
            raise LookupError(event_id)

        target_status, event_type, default_summary = ACTION_TARGETS[payload.action]
        if payload.target_status and payload.target_status != target_status:
            raise ValueError(f"Action {payload.action} must target {target_status}.")

        current = self.store.get_state(event_id)
        if current is None:
            raise LookupError(event_id)

        from_status = current.current_status
        if payload.action == "reopen_review" and from_status not in {"confirmed", "rejected", "archived"}:
            raise ValueError(f"Illegal review state transition: {from_status} -> {target_status}.")
        if target_status not in ALLOWED_TRANSITIONS[from_status]:
            raise ValueError(f"Illegal review state transition: {from_status} -> {target_status}.")

        summary = payload.summary.strip() or default_summary
        return self.store.change_state(
            event_id=event_id,
            to_status=target_status,
            event_type=event_type,
            summary=summary,
            assigned_engineer=payload.assigned_engineer,
        )

    def list_timeline(self, event_id: str) -> list[ReviewTimelineDTO] | None:
        self._initialize()
        if not self._event_exists(event_id):
            return None
        return self.store.list_timeline(event_id)

    def list_feedback(self, event_id: str | None = None) -> list[FeedbackRecordDTO]:
        self._initialize()
        return self.store.list_feedback(event_id)

    def list_cases(self) -> list[CaseBaseEntryDTO]:
        self._initialize()
        return self.store.list_cases()

    def list_candidate_reports(self, event_id: str) -> list[CandidateReportDTO]:
        self._initialize()
        if not self._event_exists(event_id):
            raise LookupError(event_id)
        return self.store.list_candidate_reports(event_id)

    def get_candidate_report(self, candidate_report_id: str) -> CandidateReportDTO | None:
        self._initialize()
        return self.store.get_candidate_report(candidate_report_id)

    def provider_status(self) -> ProviderStatusDTO:
        config = load_candidate_provider_config()
        settings = load_real_provider_settings()
        real_provider_available = config.provider_name in supported_real_provider_names()
        secret_present = bool(settings.api_key)
        base_url_present = bool(settings.base_url)
        model_present = bool(settings.model_name)
        manual_smoke_flag_enabled = _env_flag("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED")
        readiness_blockers: list[str] = []
        if config.provider_name in supported_real_provider_names():
            if not secret_present:
                readiness_blockers.append("missing_secret")
            if not base_url_present:
                readiness_blockers.append("missing_base_url")
            if not model_present:
                readiness_blockers.append("missing_model")
            if not manual_smoke_flag_enabled:
                readiness_blockers.append("manual_live_smoke_disabled")
        elif config.provider_name not in supported_fake_provider_names() and config.provider_name != DEFAULT_CANDIDATE_GENERATOR:
            readiness_blockers.append("provider_unavailable")
        network_call_allowed = bool(
            real_provider_available
            and config.live_provider_enabled
            and secret_present
            and base_url_present
            and model_present
            and manual_smoke_flag_enabled
        )
        return ProviderStatusDTO(
            configured_provider=config.provider_name,
            live_provider_enabled=config.live_provider_enabled,
            fallback_provider=config.fallback_provider_name,
            timeout_seconds=config.timeout_seconds,
            supported_fake_providers=supported_fake_provider_names(),
            real_provider_adapters_available=real_provider_available,
            network_model_calls_enabled=network_call_allowed,
            adapter_available=real_provider_available,
            live_mode_enabled=config.live_provider_enabled,
            secret_present=secret_present,
            base_url_present=base_url_present,
            model_present=model_present,
            manual_smoke_flag_enabled=manual_smoke_flag_enabled,
            network_call_allowed=network_call_allowed,
            readiness_blockers=readiness_blockers,
        )

    def list_provider_runs(
        self,
        event_id: str,
        *,
        status: str | None = None,
        error_code: str | None = None,
        provider_name: str | None = None,
        limit: int | None = None,
    ) -> list[CandidateProviderRunDTO]:
        self._initialize()
        if not self._event_exists(event_id):
            raise LookupError(event_id)
        return self.store.list_provider_runs(
            event_id,
            status=status,
            error_code=error_code,
            provider_name=provider_name,
            limit=limit,
        )

    def provider_runs_markdown(
        self,
        event_id: str,
        *,
        status: str | None = None,
        error_code: str | None = None,
        provider_name: str | None = None,
        limit: int | None = None,
    ) -> str:
        runs = self.list_provider_runs(
            event_id,
            status=status,
            error_code=error_code,
            provider_name=provider_name,
            limit=limit,
        )
        rows = [
            "# Provider Audit",
            "",
            f"- Event ID: `{event_id}`",
            f"- Runs: `{len(runs)}`",
            "",
        ]
        if not runs:
            rows.append("No provider audit rows matched the selected filters.")
            rows.append("")
            return "\n".join(rows)
        for run in runs:
            rows.extend(
                [
                    f"## {run.provider_run_id}",
                    "",
                    f"- provider_run_id: `{run.provider_run_id}`",
                    f"- candidate_report_id: `{run.candidate_report_id or 'none'}`",
                    f"- provider_name: `{run.provider_name}`",
                    f"- provider_mode: `{run.provider_mode}`",
                    f"- status: `{run.status}`",
                    f"- trigger_source: `{run.trigger_source}`",
                    f"- fallback_used: `{str(run.fallback_used).lower()}`",
                    f"- fallback_reason: `{run.fallback_reason or 'none'}`",
                    f"- error_code: `{run.error_code or 'none'}`",
                    f"- duration_ms: `{run.duration_ms}`",
                    f"- request_fingerprint: `{run.request_fingerprint}`",
                    f"- response_fingerprint: `{run.response_fingerprint or 'none'}`",
                    f"- created_at: `{run.created_at.isoformat()}`",
                    "",
                ]
            )
        return "\n".join(rows)

    def get_provider_run_by_candidate(self, candidate_report_id: str) -> CandidateProviderRunDTO | None:
        self._initialize()
        if self.store.get_candidate_report(candidate_report_id) is None:
            return None
        return self.store.get_provider_run_by_candidate(candidate_report_id)

    def get_case(self, case_id: str) -> CaseBaseEntryDTO | None:
        self._initialize()
        return self.store.get_case(case_id)

    def list_similar_cases(self, event_id: str) -> list[SimilarCaseDTO]:
        self._initialize()
        events = self.adapter.load_events()
        event = next((item for item in events if item["event_id"] == event_id), None)
        if event is None:
            raise LookupError(event_id)

        matches = [
            similar
            for case in self.store.list_cases()
            if case.source_event_id != event_id
            for similar in [_score_similar_case(event, case)]
            if similar.score > 0
        ]
        return sorted(
            matches,
            key=lambda item: (
                -item.score,
                0 if item.case_status == "active" else 1,
                -item.updated_at.timestamp(),
                item.case_id,
            ),
        )

    def create_case_draft(self, event_id: str) -> CaseBaseEntryDTO:
        self._initialize()
        events = self.adapter.load_events()
        event = next((item for item in events if item["event_id"] == event_id), None)
        if event is None:
            raise LookupError(event_id)
        if self.store.get_case_by_event(event_id):
            raise FileExistsError(event_id)

        reports = self.adapter.load_reports()
        report = next((item for item in reports if item.get("event_id") == event_id), None)
        if report is None:
            raise LookupError(f"report:{event_id}")

        review_state = self.store.get_state(event_id)
        if review_state is None:
            raise LookupError(event_id)

        feedback = self.store.list_feedback(event_id)
        latest_feedback = feedback[-1] if feedback else None
        now = datetime.now(timezone.utc)
        entry = CaseBaseEntryDTO(
            case_id=f"CASE-{uuid4().hex[:12]}",
            source_event_id=event_id,
            source_report_id=report["report_id"],
            anomaly_type=event["event_type"],
            machine_id=event["machine_id"],
            component_id=event["component_id"],
            review_status=review_state.current_status,
            title=f"{event['event_type']} reviewed case",
            symptom_summary=event.get("feature_summary") or _feature_summary(event),
            confirmed_cause=latest_feedback.actual_cause if latest_feedback else "",
            final_action=latest_feedback.final_action if latest_feedback else "",
            evidence_refs=[item["evidence_id"] for item in report.get("evidence", [])],
            applicability_notes=latest_feedback.engineer_notes if latest_feedback else "",
            case_status="draft",
            created_at=now,
            updated_at=now,
        )
        return self.store.create_case(entry)

    def create_candidate_report(
        self,
        event_id: str,
        *,
        manual_live_smoke_requested: bool = False,
    ) -> CandidateReportDTO:
        self._initialize()
        events = self.adapter.load_events()
        event = next((item for item in events if item["event_id"] == event_id), None)
        if event is None:
            raise LookupError(event_id)

        reports = self.adapter.load_reports()
        report = next((item for item in reports if item.get("event_id") == event_id), None)
        if report is None:
            raise LookupError(f"report:{event_id}")

        evidence_refs = [item["evidence_id"] for item in report.get("evidence", [])]
        similar_cases = self.list_similar_cases(event_id)[:3]
        config = load_candidate_provider_config()
        request = CandidateProviderRequest(
            event_id=event_id,
            source_report_id=report["report_id"],
            event_summary=event.get("feature_summary") or _feature_summary(event),
            report_summary=report.get("executive_summary", ""),
            allowed_evidence_ids=tuple(evidence_refs),
            similar_case_titles=tuple(item.title for item in similar_cases),
            safety_boundary=MANDATORY_SAFETY_NOTE,
        )
        if config.provider_name == DEFAULT_CANDIDATE_GENERATOR:
            return self.store.create_candidate_report(
                _deterministic_candidate_entry(
                    event=event,
                    report=report,
                    similar_cases=similar_cases,
                    evidence_refs=evidence_refs,
                    provider_mode="deterministic",
                    provider_status="not_requested",
                    fallback_used=False,
                    provider_audit_id=None,
                )
            )

        request_fingerprint = fingerprint_payload(request)
        if not config.live_provider_enabled:
            provider_audit_id = self.store.create_provider_run(
                event_id=event_id,
                provider_mode="deterministic",
                provider_name=config.provider_name,
                status="disabled_fallback",
                fallback_used=True,
                fallback_reason="live provider mode disabled",
                duration_ms=0,
                request_fingerprint=request_fingerprint,
                response_fingerprint=None,
                error_code="live_disabled",
                trigger_source=_trigger_source(manual_live_smoke_requested),
            )
            created = self.store.create_candidate_report(
                _deterministic_candidate_entry(
                    event=event,
                    report=report,
                    similar_cases=similar_cases,
                    evidence_refs=evidence_refs,
                    provider_mode="deterministic",
                    provider_status="disabled_fallback",
                    fallback_used=True,
                    provider_audit_id=provider_audit_id,
                )
            )
            self.store.attach_provider_run_candidate(provider_audit_id, created.candidate_report_id)
            return created

        provider = get_fake_provider(config.provider_name) or get_real_provider(config.provider_name)
        if provider is None:
            return self._create_fallback_or_raise(
                event=event,
                report=report,
                similar_cases=similar_cases,
                evidence_refs=evidence_refs,
                config_provider_name=config.provider_name,
                fallback_provider_name=config.fallback_provider_name,
                request_fingerprint=request_fingerprint,
                reason="unknown provider",
                error_code="provider_not_found",
                trigger_source=_trigger_source(manual_live_smoke_requested),
            )
        if config.provider_name in supported_real_provider_names() and not manual_live_smoke_requested:
            return self._create_fallback_or_raise(
                event=event,
                report=report,
                similar_cases=similar_cases,
                evidence_refs=evidence_refs,
                config_provider_name=config.provider_name,
                fallback_provider_name=config.fallback_provider_name,
                request_fingerprint=request_fingerprint,
                reason="manual live smoke endpoint was not used",
                error_code="manual_live_smoke_disabled",
                trigger_source=NORMAL_CANDIDATE_TRIGGER_SOURCE,
            )

        started_at = perf_counter()
        try:
            result = validate_provider_result(
                provider.generate(request),
                set(evidence_refs),
            )
        except Exception as exc:
            return self._create_fallback_or_raise(
                event=event,
                report=report,
                similar_cases=similar_cases,
                evidence_refs=evidence_refs,
                config_provider_name=config.provider_name,
                fallback_provider_name=config.fallback_provider_name,
                request_fingerprint=request_fingerprint,
                reason=str(exc),
                error_code=provider_error_code(exc) if config.provider_name in supported_real_provider_names() else "provider_error",
                duration_ms=int((perf_counter() - started_at) * 1000),
                trigger_source=_trigger_source(manual_live_smoke_requested),
            )

        provider_audit_id = self.store.create_provider_run(
            event_id=event_id,
            provider_mode="live",
            provider_name=config.provider_name,
            status="succeeded",
            fallback_used=False,
            fallback_reason=None,
            duration_ms=int((perf_counter() - started_at) * 1000),
            request_fingerprint=request_fingerprint,
            response_fingerprint=fingerprint_payload(result),
            error_code=None,
            trigger_source=_trigger_source(manual_live_smoke_requested),
        )
        created = self.store.create_candidate_report(
            _provider_candidate_entry(
                event_id=event_id,
                source_report_id=report["report_id"],
                result=result,
                provider_mode="live",
                provider_status="succeeded",
                fallback_used=False,
                provider_audit_id=provider_audit_id,
            )
        )
        self.store.attach_provider_run_candidate(provider_audit_id, created.candidate_report_id)
        return created

    def create_manual_provider_smoke_report(self, event_id: str) -> CandidateReportDTO:
        self._initialize()
        if not self._event_exists(event_id):
            raise LookupError(event_id)
        if self.store.count_provider_runs(event_id, trigger_source=MANUAL_SMOKE_TRIGGER_SOURCE) >= 1:
            raise ManualSmokeLimitExceededError("Manual smoke limit reached for this event.")
        return self.create_candidate_report(event_id, manual_live_smoke_requested=True)

    def _create_fallback_or_raise(
        self,
        *,
        event: dict,
        report: dict,
        similar_cases: list[SimilarCaseDTO],
        evidence_refs: list[str],
        config_provider_name: str,
        fallback_provider_name: str | None,
        request_fingerprint: str,
        reason: str,
        error_code: str,
        duration_ms: int = 0,
        trigger_source: str = NORMAL_CANDIDATE_TRIGGER_SOURCE,
    ) -> CandidateReportDTO:
        if fallback_provider_name != DEFAULT_CANDIDATE_GENERATOR:
            self.store.create_provider_run(
                event_id=event["event_id"],
                provider_mode="live",
                provider_name=config_provider_name,
                status="failed",
                fallback_used=False,
                fallback_reason=reason,
                duration_ms=duration_ms,
                request_fingerprint=request_fingerprint,
                response_fingerprint=None,
                error_code=error_code,
                trigger_source=trigger_source,
            )
            raise ProviderUnavailableError(f"Provider {config_provider_name} failed and no fallback is configured.")

        provider_audit_id = self.store.create_provider_run(
            event_id=event["event_id"],
            provider_mode="deterministic",
            provider_name=config_provider_name,
            status="failed_fallback",
            fallback_used=True,
            fallback_reason=reason,
            duration_ms=duration_ms,
            request_fingerprint=request_fingerprint,
            response_fingerprint=None,
            error_code=error_code,
            trigger_source=trigger_source,
        )
        created = self.store.create_candidate_report(
            _deterministic_candidate_entry(
                event=event,
                report=report,
                similar_cases=similar_cases,
                evidence_refs=evidence_refs,
                provider_mode="deterministic",
                provider_status="failed_fallback",
                fallback_used=True,
                provider_audit_id=provider_audit_id,
            )
        )
        self.store.attach_provider_run_candidate(provider_audit_id, created.candidate_report_id)
        return created

    def update_candidate_report(
        self,
        candidate_report_id: str,
        payload: CandidateReportUpdateDTO,
    ) -> CandidateReportDTO | None:
        self._initialize()
        current = self.store.get_candidate_report(candidate_report_id)
        if current is None:
            return None
        if current.candidate_status != "draft" or payload.candidate_status not in {"reviewed", "rejected"}:
            raise ValueError(
                f"Illegal candidate report transition: {current.candidate_status} -> {payload.candidate_status}."
            )
        event_type = (
            "candidate_report_reviewed"
            if payload.candidate_status == "reviewed"
            else "candidate_report_rejected"
        )
        return self.store.update_candidate_report_status(
            candidate_report_id,
            payload.candidate_status,
            event_type,
            quality_usefulness=_optional_clean_text(payload.quality_usefulness),
            evidence_alignment=_optional_clean_text(payload.evidence_alignment),
            missing_or_wrong_points=_clean_text(payload.missing_or_wrong_points),
            engineer_notes=_clean_text(payload.engineer_notes),
        )

    def record_candidate_markdown_export(self, candidate_report_id: str) -> CandidateReportDTO | None:
        self._initialize()
        report = self.store.get_candidate_report(candidate_report_id)
        if report is None:
            return None
        self.store.record_candidate_export(
            candidate_report_id=report.candidate_report_id,
            event_id=report.event_id,
            export_format="markdown",
            export_scope="candidate_report",
            sanitized=True,
        )
        return self.store.get_candidate_report(candidate_report_id)

    def update_case(self, case_id: str, payload: CaseBaseEntryUpdateDTO) -> CaseBaseEntryDTO | None:
        self._initialize()
        return self.store.update_case(case_id, payload)

    def append_feedback(self, payload: FeedbackCreateDTO) -> FeedbackRecordDTO:
        self._initialize()
        if not self._event_exists(payload.event_id):
            raise LookupError(payload.event_id)
        return self.store.append_feedback(payload)

    def status_by_event(self) -> dict[str, ReviewStatus]:
        self._initialize()
        return {item.event_id: item.current_status for item in self.store.list_states()}

    def _initialize(self) -> None:
        self.store.initialize_events([event["event_id"] for event in self.adapter.load_events()])

    def _event_exists(self, event_id: str) -> bool:
        return any(event["event_id"] == event_id for event in self.adapter.load_events())


def _feature_summary(event: dict) -> str:
    features = event.get("features", [])
    descriptions = [item.get("description", "") for item in features if item.get("description")]
    return " ".join(descriptions) or event.get("event_type", "")


def _env_flag(name: str) -> bool:
    import os

    return os.getenv(name, "").strip().lower() == "true"


def _clean_text(value: str | None) -> str:
    return (value or "").strip()


def _optional_clean_text(value: str | None) -> str | None:
    cleaned = _clean_text(value)
    return cleaned or None


def _trigger_source(manual_live_smoke_requested: bool) -> str:
    return MANUAL_SMOKE_TRIGGER_SOURCE if manual_live_smoke_requested else NORMAL_CANDIDATE_TRIGGER_SOURCE


def _score_similar_case(event: dict, case: CaseBaseEntryDTO) -> SimilarCaseDTO:
    score = 0
    reasons: list[str] = []
    if case.anomaly_type == event["event_type"]:
        score += 50
        reasons.append("same anomaly_type (+50)")
    if case.component_id == event["component_id"]:
        score += 20
        reasons.append("same component_id (+20)")
    if case.machine_id == event["machine_id"]:
        score += 10
        reasons.append("same machine_id (+10)")
    if case.case_status == "active":
        score += 10
        reasons.append("active case_status (+10)")

    return SimilarCaseDTO(
        case_id=case.case_id,
        source_event_id=case.source_event_id,
        title=case.title,
        anomaly_type=case.anomaly_type,
        machine_id=case.machine_id,
        component_id=case.component_id,
        case_status=case.case_status,
        score=score,
        match_reasons=reasons,
        confirmed_cause=case.confirmed_cause,
        final_action=case.final_action,
        updated_at=case.updated_at,
    )


def _deterministic_candidate_entry(
    *,
    event: dict,
    report: dict,
    similar_cases: list[SimilarCaseDTO],
    evidence_refs: list[str],
    provider_mode: str,
    provider_status: str,
    fallback_used: bool,
    provider_audit_id: str | None,
) -> CandidateReportDTO:
    return CandidateReportDTO(
        candidate_report_id=f"CAND-{uuid4().hex[:12]}",
        event_id=event["event_id"],
        source_report_id=report["report_id"],
        generator_name=DEFAULT_CANDIDATE_GENERATOR,
        title=f"Candidate draft: {event['event_type']} on {event['machine_id']}/{event['component_id']}",
        summary=_candidate_summary(event, report, similar_cases),
        evidence_refs=evidence_refs,
        missing_information=_candidate_missing_information(report, similar_cases),
        safety_notes=[
            "Candidate draft only; engineer review is required.",
            "Does not replace the frozen report or final safety review.",
            "Does not connect to or control CNC/PLC/SCADA equipment.",
        ],
        candidate_status="draft",
        created_at=datetime.now(timezone.utc),
        provider_mode=provider_mode,
        provider_status=provider_status,
        fallback_used=fallback_used,
        provider_audit_id=provider_audit_id,
    )


def _provider_candidate_entry(
    *,
    event_id: str,
    source_report_id: str,
    result: CandidateProviderResult,
    provider_mode: str,
    provider_status: str,
    fallback_used: bool,
    provider_audit_id: str,
) -> CandidateReportDTO:
    return CandidateReportDTO(
        candidate_report_id=f"CAND-{uuid4().hex[:12]}",
        event_id=event_id,
        source_report_id=source_report_id,
        generator_name=result.generator_name,
        title=result.title,
        summary=result.summary,
        evidence_refs=result.evidence_refs,
        missing_information=result.missing_information,
        safety_notes=result.safety_notes,
        candidate_status="draft",
        created_at=datetime.now(timezone.utc),
        provider_mode=provider_mode,
        provider_status=provider_status,
        fallback_used=fallback_used,
        provider_audit_id=provider_audit_id,
    )


def _candidate_summary(event: dict, report: dict, similar_cases: list[SimilarCaseDTO]) -> str:
    observations = report.get("key_observations", [])
    primary_observation = observations[0] if observations else event.get("feature_summary") or _feature_summary(event)
    likely_causes = [
        item.get("cause", "")
        for item in report.get("possible_causes", [])
        if item.get("cause")
    ][:2]
    actions = [
        item.get("action", "")
        for item in report.get("recommended_actions", [])
        if item.get("action")
    ][:2]
    similar_titles = [item.title for item in similar_cases]
    if not similar_titles:
        similar_titles = ["No similar cases found in current SQLite case base."]

    return "\n".join(
        [
            f"Candidate draft for {event['event_type']} on {event['machine_id']}/{event['component_id']}.",
            f"Frozen report summary: {report.get('executive_summary', '')}",
            f"Primary observation: {primary_observation}",
            f"Likely causes to review: {'; '.join(likely_causes) or 'Not provided by frozen report.'}",
            f"Suggested engineer checks: {'; '.join(actions) or 'Not provided by frozen report.'}",
            f"Similar cases considered: {'; '.join(similar_titles)}",
        ]
    )


def _candidate_missing_information(report: dict, similar_cases: list[SimilarCaseDTO]) -> list[str]:
    seen: set[str] = set()
    items: list[str] = []
    for item in report.get("missing_information", []):
        if item and item not in seen:
            seen.add(item)
            items.append(item)
        if len(items) >= 8:
            break
    if not similar_cases:
        items.append("No similar cases found in current SQLite case base.")
    return items
