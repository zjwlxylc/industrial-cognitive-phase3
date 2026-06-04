from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator
from uuid import uuid4

from backend.app.schemas.review import FeedbackCreateDTO, FeedbackRecordDTO, ReviewStatus
from backend.app.schemas.provider import CandidateProviderRunDTO
from backend.app.schemas.review_state import (
    CandidateReportDTO,
    CandidateExportRecordDTO,
    CaseBaseEntryDTO,
    CaseBaseEntryUpdateDTO,
    ReviewStateDTO,
    ReviewTimelineDTO,
)


class SQLiteReviewStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()

    def initialize_events(self, event_ids: list[str]) -> None:
        now = _now()
        with self._connect() as conn:
            for event_id in event_ids:
                exists = conn.execute(
                    "SELECT 1 FROM review_states WHERE event_id = ?",
                    (event_id,),
                ).fetchone()
                if exists:
                    continue
                conn.execute(
                    """
                    INSERT INTO review_states (
                      event_id, current_status, assigned_engineer, updated_at, created_at
                    ) VALUES (?, ?, NULL, ?, ?)
                    """,
                    (event_id, "unreviewed", now, now),
                )
                conn.execute(
                    """
                    INSERT INTO review_timeline (
                      timeline_id, event_id, event_type, from_status, to_status, summary, created_at
                    ) VALUES (?, ?, ?, NULL, ?, ?, ?)
                    """,
                    (
                        _id("TL"),
                        event_id,
                        "event_imported",
                        "unreviewed",
                        "Event imported from read-only fixture snapshot.",
                        now,
                    ),
                )

    def list_states(self, status: ReviewStatus | None = None) -> list[ReviewStateDTO]:
        sql = "SELECT * FROM review_states"
        params: tuple[str, ...] = ()
        if status:
            sql += " WHERE current_status = ?"
            params = (status,)
        sql += " ORDER BY created_at, event_id"
        with self._connect() as conn:
            return [self._state(row) for row in conn.execute(sql, params).fetchall()]

    def get_state(self, event_id: str) -> ReviewStateDTO | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM review_states WHERE event_id = ?",
                (event_id,),
            ).fetchone()
        return self._state(row) if row else None

    def change_state(
        self,
        event_id: str,
        to_status: ReviewStatus,
        event_type: str,
        summary: str,
        assigned_engineer: str | None,
    ) -> ReviewStateDTO:
        now = _now()
        with self._connect() as conn:
            current = conn.execute(
                "SELECT current_status FROM review_states WHERE event_id = ?",
                (event_id,),
            ).fetchone()
            from_status = current["current_status"]
            conn.execute(
                """
                UPDATE review_states
                SET current_status = ?, assigned_engineer = COALESCE(?, assigned_engineer), updated_at = ?
                WHERE event_id = ?
                """,
                (to_status, assigned_engineer, now, event_id),
            )
            conn.execute(
                """
                INSERT INTO review_timeline (
                  timeline_id, event_id, event_type, from_status, to_status, summary, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (_id("TL"), event_id, event_type, from_status, to_status, summary, now),
            )
        state = self.get_state(event_id)
        if state is None:
            raise LookupError(event_id)
        return state

    def list_feedback(self, event_id: str | None = None) -> list[FeedbackRecordDTO]:
        sql = "SELECT * FROM review_feedback"
        params: tuple[str, ...] = ()
        if event_id:
            sql += " WHERE event_id = ?"
            params = (event_id,)
        sql += " ORDER BY created_at, feedback_id"
        with self._connect() as conn:
            return [self._feedback(row) for row in conn.execute(sql, params).fetchall()]

    def append_feedback(self, payload: FeedbackCreateDTO) -> FeedbackRecordDTO:
        now = _now()
        feedback_id = _id("MVP-FB")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO review_feedback (
                  feedback_id, event_id, report_id, review_status, is_ai_assessment_correct,
                  actual_cause, final_action, should_add_to_case_base, engineer_notes,
                  human_confirmation, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    feedback_id,
                    payload.event_id,
                    payload.report_id,
                    payload.review_status,
                    _bool_to_int(payload.is_ai_assessment_correct),
                    payload.actual_cause,
                    payload.final_action,
                    int(payload.should_add_to_case_base),
                    payload.engineer_notes,
                    int(payload.human_confirmation),
                    now,
                ),
            )
            summary = payload.engineer_notes or payload.final_action or "Engineer feedback submitted."
            conn.execute(
                """
                INSERT INTO review_timeline (
                  timeline_id, event_id, event_type, from_status, to_status, summary, created_at
                ) VALUES (?, ?, ?, NULL, ?, ?, ?)
                """,
                (_id("TL"), payload.event_id, "feedback_submitted", payload.review_status, summary, now),
            )
        records = self.list_feedback(payload.event_id)
        return next(item for item in records if item.feedback_id == feedback_id)

    def list_timeline(self, event_id: str) -> list[ReviewTimelineDTO]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM review_timeline WHERE event_id = ? ORDER BY rowid",
                (event_id,),
            ).fetchall()
        return [self._timeline(row) for row in rows]

    def list_cases(self) -> list[CaseBaseEntryDTO]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM case_base_entries ORDER BY updated_at DESC, case_id",
            ).fetchall()
        return [self._case(row) for row in rows]

    def list_candidate_reports(self, event_id: str) -> list[CandidateReportDTO]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM candidate_reports WHERE event_id = ? ORDER BY created_at, candidate_report_id",
                (event_id,),
            ).fetchall()
        return [self._candidate_report(row) for row in rows]

    def get_candidate_report(self, candidate_report_id: str) -> CandidateReportDTO | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM candidate_reports WHERE candidate_report_id = ?",
                (candidate_report_id,),
            ).fetchone()
        return self._candidate_report(row) if row else None

    def get_case(self, case_id: str) -> CaseBaseEntryDTO | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM case_base_entries WHERE case_id = ?",
                (case_id,),
            ).fetchone()
        return self._case(row) if row else None

    def get_case_by_event(self, event_id: str) -> CaseBaseEntryDTO | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM case_base_entries WHERE source_event_id = ?",
                (event_id,),
            ).fetchone()
        return self._case(row) if row else None

    def create_case(self, entry: CaseBaseEntryDTO) -> CaseBaseEntryDTO:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO case_base_entries (
                  case_id, source_event_id, source_report_id, anomaly_type, machine_id,
                  component_id, review_status, title, symptom_summary, confirmed_cause,
                  final_action, evidence_refs, applicability_notes, case_status,
                  created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.case_id,
                    entry.source_event_id,
                    entry.source_report_id,
                    entry.anomaly_type,
                    entry.machine_id,
                    entry.component_id,
                    entry.review_status,
                    entry.title,
                    entry.symptom_summary,
                    entry.confirmed_cause,
                    entry.final_action,
                    json.dumps(entry.evidence_refs, ensure_ascii=False),
                    entry.applicability_notes,
                    entry.case_status,
                    entry.created_at.isoformat(),
                    entry.updated_at.isoformat(),
                ),
            )
        created = self.get_case(entry.case_id)
        if created is None:
            raise LookupError(entry.case_id)
        return created

    def create_candidate_report(self, entry: CandidateReportDTO) -> CandidateReportDTO:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO candidate_reports (
                  candidate_report_id, event_id, source_report_id, generator_name,
                  title, summary, evidence_refs, missing_information, safety_notes,
                  candidate_status, created_at, provider_mode, provider_status,
                  fallback_used, provider_audit_id, quality_usefulness,
                  evidence_alignment, missing_or_wrong_points, engineer_notes,
                  reviewed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.candidate_report_id,
                    entry.event_id,
                    entry.source_report_id,
                    entry.generator_name,
                    entry.title,
                    entry.summary,
                    json.dumps(entry.evidence_refs, ensure_ascii=False),
                    json.dumps(entry.missing_information, ensure_ascii=False),
                    json.dumps(entry.safety_notes, ensure_ascii=False),
                    entry.candidate_status,
                    entry.created_at.isoformat(),
                    entry.provider_mode,
                    entry.provider_status,
                    _bool_to_int(entry.fallback_used),
                    entry.provider_audit_id,
                    entry.quality_usefulness,
                    entry.evidence_alignment,
                    entry.missing_or_wrong_points,
                    entry.engineer_notes,
                    entry.reviewed_at.isoformat() if entry.reviewed_at else None,
                ),
            )
            conn.execute(
                """
                INSERT INTO review_timeline (
                  timeline_id, event_id, event_type, from_status, to_status, summary, created_at
                ) VALUES (?, ?, ?, NULL, NULL, ?, ?)
                """,
                (
                    _id("TL"),
                    entry.event_id,
                    "candidate_report_generated",
                    f"Candidate report {entry.candidate_report_id} generated for engineer review.",
                    entry.created_at.isoformat(),
                ),
            )
        reports = self.list_candidate_reports(entry.event_id)
        return next(item for item in reports if item.candidate_report_id == entry.candidate_report_id)

    def create_provider_run(
        self,
        *,
        event_id: str,
        provider_mode: str,
        provider_name: str,
        status: str,
        fallback_used: bool,
        fallback_reason: str | None,
        duration_ms: int,
        request_fingerprint: str,
        response_fingerprint: str | None,
        error_code: str | None,
        trigger_source: str = "candidate_report",
    ) -> str:
        provider_run_id = _id("PRV")
        now = _now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO candidate_provider_runs (
                  provider_run_id, candidate_report_id, event_id, provider_mode,
                  provider_name, model_name, prompt_template_version, status,
                  fallback_used, fallback_reason, duration_ms, request_fingerprint,
                  response_fingerprint, error_code, trigger_source, created_at
                ) VALUES (?, NULL, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    provider_run_id,
                    event_id,
                    provider_mode,
                    provider_name,
                    "phase2_1_fake_provider_boundary_v1",
                    status,
                    int(fallback_used),
                    fallback_reason,
                    duration_ms,
                    request_fingerprint,
                    response_fingerprint,
                    error_code,
                    trigger_source,
                    now,
                ),
            )
        return provider_run_id

    def attach_provider_run_candidate(self, provider_run_id: str, candidate_report_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE candidate_provider_runs
                SET candidate_report_id = ?
                WHERE provider_run_id = ?
                """,
                (candidate_report_id, provider_run_id),
            )

    def list_provider_runs(
        self,
        event_id: str,
        *,
        status: str | None = None,
        error_code: str | None = None,
        provider_name: str | None = None,
        trigger_source: str | None = None,
        limit: int | None = None,
    ) -> list[CandidateProviderRunDTO]:
        clauses = ["event_id = ?"]
        params: list[str | int] = [event_id]
        if status:
            clauses.append("status = ?")
            params.append(status)
        if error_code:
            clauses.append("error_code = ?")
            params.append(error_code)
        if provider_name:
            clauses.append("provider_name = ?")
            params.append(provider_name)
        if trigger_source:
            clauses.append("trigger_source = ?")
            params.append(trigger_source)
        sql = f"SELECT * FROM candidate_provider_runs WHERE {' AND '.join(clauses)} ORDER BY rowid DESC"
        if limit is not None:
            sql += " LIMIT ?"
            params.append(max(1, min(limit, 100)))
        with self._connect() as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
        return [self._provider_run(row) for row in rows]

    def count_provider_runs(
        self,
        event_id: str,
        *,
        trigger_source: str | None = None,
    ) -> int:
        clauses = ["event_id = ?"]
        params: list[str] = [event_id]
        if trigger_source:
            clauses.append("trigger_source = ?")
            params.append(trigger_source)
        sql = f"SELECT COUNT(*) FROM candidate_provider_runs WHERE {' AND '.join(clauses)}"
        with self._connect() as conn:
            return int(conn.execute(sql, tuple(params)).fetchone()[0])

    def get_provider_run_by_candidate(self, candidate_report_id: str) -> CandidateProviderRunDTO | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT * FROM candidate_provider_runs
                WHERE candidate_report_id = ?
                ORDER BY created_at DESC, provider_run_id DESC
                LIMIT 1
                """,
                (candidate_report_id,),
            ).fetchone()
        return self._provider_run(row) if row else None

    def update_candidate_report_status(
        self,
        candidate_report_id: str,
        candidate_status: str,
        timeline_event_type: str,
        *,
        quality_usefulness: str | None = None,
        evidence_alignment: str | None = None,
        missing_or_wrong_points: str = "",
        engineer_notes: str = "",
    ) -> CandidateReportDTO | None:
        current = self.get_candidate_report(candidate_report_id)
        if current is None:
            return None

        now = _now()
        with self._connect() as conn:
            result = conn.execute(
                """
                UPDATE candidate_reports
                SET candidate_status = ?,
                    quality_usefulness = ?,
                    evidence_alignment = ?,
                    missing_or_wrong_points = ?,
                    engineer_notes = ?,
                    reviewed_at = ?
                WHERE candidate_report_id = ?
                """,
                (
                    candidate_status,
                    quality_usefulness,
                    evidence_alignment,
                    missing_or_wrong_points,
                    engineer_notes,
                    now,
                    candidate_report_id,
                ),
            )
            if result.rowcount == 0:
                return None
            conn.execute(
                """
                INSERT INTO review_timeline (
                  timeline_id, event_id, event_type, from_status, to_status, summary, created_at
                ) VALUES (?, ?, ?, NULL, NULL, ?, ?)
                """,
                (
                    _id("TL"),
                    current.event_id,
                    timeline_event_type,
                    f"Candidate report {candidate_report_id} marked {candidate_status} by engineer.",
                    now,
                ),
            )
        return self.get_candidate_report(candidate_report_id)

    def record_candidate_export(
        self,
        *,
        candidate_report_id: str,
        event_id: str,
        export_format: str,
        export_scope: str,
        sanitized: bool,
    ) -> CandidateExportRecordDTO:
        export_id = _id("EXP")
        exported_at = _now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO candidate_export_records (
                  export_id, candidate_report_id, event_id, export_format,
                  export_scope, sanitized, exported_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    export_id,
                    candidate_report_id,
                    event_id,
                    export_format,
                    export_scope,
                    int(sanitized),
                    exported_at,
                ),
            )
        records = self.list_candidate_export_records(candidate_report_id)
        return next(item for item in records if item.export_id == export_id)

    def list_candidate_export_records(self, candidate_report_id: str) -> list[CandidateExportRecordDTO]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM candidate_export_records
                WHERE candidate_report_id = ?
                ORDER BY exported_at, export_id
                """,
                (candidate_report_id,),
            ).fetchall()
        return [self._candidate_export_record(row) for row in rows]

    def update_case(self, case_id: str, payload: CaseBaseEntryUpdateDTO) -> CaseBaseEntryDTO | None:
        changes = payload.model_dump(exclude_none=True)
        if not changes:
            return self.get_case(case_id)

        assignments = [f"{field} = ?" for field in changes]
        assignments.append("updated_at = ?")
        params = [*changes.values(), _now(), case_id]
        with self._connect() as conn:
            result = conn.execute(
                f"UPDATE case_base_entries SET {', '.join(assignments)} WHERE case_id = ?",
                params,
            )
            if result.rowcount == 0:
                return None
        return self.get_case(case_id)

    def _ensure_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS review_states (
                  event_id TEXT PRIMARY KEY,
                  current_status TEXT NOT NULL,
                  assigned_engineer TEXT,
                  updated_at TEXT NOT NULL,
                  created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS review_feedback (
                  feedback_id TEXT PRIMARY KEY,
                  event_id TEXT NOT NULL,
                  report_id TEXT NOT NULL,
                  review_status TEXT NOT NULL,
                  is_ai_assessment_correct INTEGER,
                  actual_cause TEXT,
                  final_action TEXT,
                  should_add_to_case_base INTEGER NOT NULL DEFAULT 0,
                  engineer_notes TEXT,
                  human_confirmation INTEGER NOT NULL DEFAULT 0,
                  created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS review_timeline (
                  timeline_id TEXT PRIMARY KEY,
                  event_id TEXT NOT NULL,
                  event_type TEXT NOT NULL,
                  from_status TEXT,
                  to_status TEXT,
                  summary TEXT NOT NULL,
                  created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS case_base_entries (
                  case_id TEXT PRIMARY KEY,
                  source_event_id TEXT NOT NULL UNIQUE,
                  source_report_id TEXT NOT NULL,
                  anomaly_type TEXT NOT NULL,
                  machine_id TEXT NOT NULL,
                  component_id TEXT NOT NULL,
                  review_status TEXT NOT NULL,
                  title TEXT NOT NULL,
                  symptom_summary TEXT NOT NULL,
                  confirmed_cause TEXT,
                  final_action TEXT,
                  evidence_refs TEXT NOT NULL,
                  applicability_notes TEXT,
                  case_status TEXT NOT NULL,
                  created_at TEXT NOT NULL,
                  updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS candidate_reports (
                  candidate_report_id TEXT PRIMARY KEY,
                  event_id TEXT NOT NULL,
                  source_report_id TEXT NOT NULL,
                  generator_name TEXT NOT NULL,
                  title TEXT NOT NULL,
                  summary TEXT NOT NULL,
                  evidence_refs TEXT NOT NULL,
                  missing_information TEXT NOT NULL,
                  safety_notes TEXT NOT NULL,
                  candidate_status TEXT NOT NULL,
                  created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS candidate_provider_runs (
                  provider_run_id TEXT PRIMARY KEY,
                  candidate_report_id TEXT,
                  event_id TEXT NOT NULL,
                  provider_mode TEXT NOT NULL,
                  provider_name TEXT NOT NULL,
                  model_name TEXT,
                  prompt_template_version TEXT,
                  status TEXT NOT NULL,
                  fallback_used INTEGER NOT NULL,
                  fallback_reason TEXT,
                  duration_ms INTEGER NOT NULL,
                  request_fingerprint TEXT NOT NULL,
                  response_fingerprint TEXT,
                  error_code TEXT,
                  trigger_source TEXT,
                  created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS candidate_export_records (
                  export_id TEXT PRIMARY KEY,
                  candidate_report_id TEXT NOT NULL,
                  event_id TEXT NOT NULL,
                  export_format TEXT NOT NULL,
                  export_scope TEXT NOT NULL,
                  sanitized INTEGER NOT NULL,
                  exported_at TEXT NOT NULL
                );
                """
            )
            self._ensure_column(conn, "candidate_reports", "provider_mode", "TEXT")
            self._ensure_column(conn, "candidate_reports", "provider_status", "TEXT")
            self._ensure_column(conn, "candidate_reports", "fallback_used", "INTEGER")
            self._ensure_column(conn, "candidate_reports", "provider_audit_id", "TEXT")
            self._ensure_column(conn, "candidate_reports", "quality_usefulness", "TEXT")
            self._ensure_column(conn, "candidate_reports", "evidence_alignment", "TEXT")
            self._ensure_column(conn, "candidate_reports", "missing_or_wrong_points", "TEXT")
            self._ensure_column(conn, "candidate_reports", "engineer_notes", "TEXT")
            self._ensure_column(conn, "candidate_reports", "reviewed_at", "TEXT")
            self._ensure_column(conn, "candidate_provider_runs", "trigger_source", "TEXT")

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _state(self, row: sqlite3.Row) -> ReviewStateDTO:
        return ReviewStateDTO(
            event_id=row["event_id"],
            current_status=row["current_status"],
            assigned_engineer=row["assigned_engineer"],
            updated_at=row["updated_at"],
            created_at=row["created_at"],
        )

    def _feedback(self, row: sqlite3.Row) -> FeedbackRecordDTO:
        return FeedbackRecordDTO(
            feedback_id=row["feedback_id"],
            event_id=row["event_id"],
            report_id=row["report_id"],
            review_status=row["review_status"],
            is_ai_assessment_correct=_int_to_bool(row["is_ai_assessment_correct"]),
            actual_cause=row["actual_cause"] or "",
            final_action=row["final_action"] or "",
            should_add_to_case_base=bool(row["should_add_to_case_base"]),
            engineer_notes=row["engineer_notes"] or "",
            human_confirmation=bool(row["human_confirmation"]),
            created_at=row["created_at"],
        )

    def _timeline(self, row: sqlite3.Row) -> ReviewTimelineDTO:
        return ReviewTimelineDTO(
            timeline_id=row["timeline_id"],
            event_id=row["event_id"],
            event_type=row["event_type"],
            from_status=row["from_status"],
            to_status=row["to_status"],
            summary=row["summary"],
            created_at=row["created_at"],
        )

    def _case(self, row: sqlite3.Row) -> CaseBaseEntryDTO:
        return CaseBaseEntryDTO(
            case_id=row["case_id"],
            source_event_id=row["source_event_id"],
            source_report_id=row["source_report_id"],
            anomaly_type=row["anomaly_type"],
            machine_id=row["machine_id"],
            component_id=row["component_id"],
            review_status=row["review_status"],
            title=row["title"],
            symptom_summary=row["symptom_summary"],
            confirmed_cause=row["confirmed_cause"] or "",
            final_action=row["final_action"] or "",
            evidence_refs=json.loads(row["evidence_refs"]),
            applicability_notes=row["applicability_notes"] or "",
            case_status=row["case_status"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def _candidate_report(self, row: sqlite3.Row) -> CandidateReportDTO:
        return CandidateReportDTO(
            candidate_report_id=row["candidate_report_id"],
            event_id=row["event_id"],
            source_report_id=row["source_report_id"],
            generator_name=row["generator_name"],
            title=row["title"],
            summary=row["summary"],
            evidence_refs=json.loads(row["evidence_refs"]),
            missing_information=json.loads(row["missing_information"]),
            safety_notes=json.loads(row["safety_notes"]),
            candidate_status=row["candidate_status"],
            created_at=row["created_at"],
            provider_mode=_optional_row_value(row, "provider_mode"),
            provider_status=_optional_row_value(row, "provider_status"),
            fallback_used=_int_to_bool(_optional_row_value(row, "fallback_used")),
            provider_audit_id=_optional_row_value(row, "provider_audit_id"),
            quality_usefulness=_optional_row_value(row, "quality_usefulness"),
            evidence_alignment=_optional_row_value(row, "evidence_alignment"),
            missing_or_wrong_points=_optional_row_value(row, "missing_or_wrong_points") or "",
            engineer_notes=_optional_row_value(row, "engineer_notes") or "",
            reviewed_at=_optional_row_value(row, "reviewed_at"),
            export_records=self.list_candidate_export_records(row["candidate_report_id"]),
        )

    def _provider_run(self, row: sqlite3.Row) -> CandidateProviderRunDTO:
        return CandidateProviderRunDTO(
            provider_run_id=row["provider_run_id"],
            candidate_report_id=row["candidate_report_id"],
            event_id=row["event_id"],
            provider_mode=row["provider_mode"],
            provider_name=row["provider_name"],
            model_name=row["model_name"],
            prompt_template_version=row["prompt_template_version"],
            status=row["status"],
            fallback_used=bool(row["fallback_used"]),
            fallback_reason=row["fallback_reason"],
            duration_ms=row["duration_ms"],
            request_fingerprint=row["request_fingerprint"],
            response_fingerprint=row["response_fingerprint"],
            error_code=row["error_code"],
            trigger_source=_optional_row_value(row, "trigger_source") or "candidate_report",
            created_at=row["created_at"],
        )

    def _candidate_export_record(self, row: sqlite3.Row) -> CandidateExportRecordDTO:
        return CandidateExportRecordDTO(
            export_id=row["export_id"],
            candidate_report_id=row["candidate_report_id"],
            event_id=row["event_id"],
            export_format=row["export_format"],
            export_scope=row["export_scope"],
            sanitized=bool(row["sanitized"]),
            exported_at=row["exported_at"],
        )

    def _ensure_column(self, conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
        columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in columns:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


def _bool_to_int(value: bool | None) -> int | None:
    if value is None:
        return None
    return int(value)


def _int_to_bool(value: int | None) -> bool | None:
    if value is None:
        return None
    return bool(value)


def _optional_row_value(row: sqlite3.Row, column: str):
    if column not in row.keys():
        return None
    return row[column]
