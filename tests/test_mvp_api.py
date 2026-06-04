from pathlib import Path
import sqlite3

from backend.app.main import create_app


def make_client(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    db_path = tmp_path / "review_state.db"
    monkeypatch.setenv("INDUSTRIAL_MVP_REVIEW_DB", str(db_path))
    return TestClient(create_app()), db_path


def test_events_and_timeseries_are_available(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    events = client.get("/api/events")
    assert events.status_code == 200
    event_items = events.json()
    assert len(event_items) == 3
    assert {item["review_status"] for item in event_items} == {"unreviewed"}

    timeseries = client.get("/api/timeseries")
    assert timeseries.status_code == 200
    assert len(timeseries.json()["rows"]) > 0


def test_report_evidence_and_agent_contracts(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    assert client.get(f"/api/events/{event_id}/report").status_code == 200
    assert client.get(f"/api/events/{event_id}/evidence").status_code == 200
    assert client.get(f"/api/events/{event_id}/agent-findings").status_code == 200
    assert client.get(f"/api/events/{event_id}/report-file/md").status_code == 200


def test_review_state_is_initialized_in_sqlite(tmp_path, monkeypatch) -> None:
    client, db_path = make_client(tmp_path, monkeypatch)
    states = client.get("/api/review-state")

    assert states.status_code == 200
    assert db_path.exists()
    assert len(states.json()) == 3
    assert {item["current_status"] for item in states.json()} == {"unreviewed"}

    filtered = client.get("/api/review-state?status=confirmed")
    assert filtered.status_code == 200
    assert filtered.json() == []


def test_review_action_validates_status_transitions(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    illegal = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "confirm_assessment",
            "target_status": "confirmed",
            "summary": "cannot confirm before the event is viewed",
        },
    )
    assert illegal.status_code == 400

    viewed = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "mark_viewed",
            "target_status": "viewed",
            "summary": "engineer opened the report and evidence",
        },
    )
    assert viewed.status_code == 200
    assert viewed.json()["current_status"] == "viewed"

    confirmed = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "confirm_assessment",
            "target_status": "confirmed",
            "summary": "engineer confirmed the assessment",
        },
    )
    assert confirmed.status_code == 200
    assert confirmed.json()["current_status"] == "confirmed"

    timeline = client.get(f"/api/events/{event_id}/timeline")
    assert timeline.status_code == 200
    assert [item["event_type"] for item in timeline.json()] == [
        "event_imported",
        "event_viewed",
        "human_confirmed",
    ]


def test_review_action_can_reopen_terminal_review_states(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    events = client.get("/api/events").json()

    confirmed_event = events[0]["event_id"]
    _mark_viewed_and_confirm(client, confirmed_event)

    rejected_event = events[1]["event_id"]
    viewed = client.post(
        f"/api/events/{rejected_event}/review-actions",
        json={
            "action": "mark_viewed",
            "target_status": "viewed",
            "summary": "engineer viewed the event",
        },
    )
    assert viewed.status_code == 200
    rejected = client.post(
        f"/api/events/{rejected_event}/review-actions",
        json={
            "action": "reject_assessment",
            "target_status": "rejected",
            "summary": "engineer rejected the assessment",
        },
    )
    assert rejected.status_code == 200

    archived_event = events[2]["event_id"]
    _mark_viewed_and_confirm(client, archived_event)
    archived = client.post(
        f"/api/events/{archived_event}/review-actions",
        json={
            "action": "archive_event",
            "target_status": "archived",
            "summary": "engineer archived the event",
        },
    )
    assert archived.status_code == 200

    for event_id in [confirmed_event, rejected_event, archived_event]:
        reopened = client.post(
            f"/api/events/{event_id}/review-actions",
            json={
                "action": "reopen_review",
                "target_status": "viewed",
                "summary": "engineer reopened the review",
            },
        )
        assert reopened.status_code == 200
        assert reopened.json()["current_status"] == "viewed"
        timeline = client.get(f"/api/events/{event_id}/timeline")
        assert timeline.status_code == 200
        assert timeline.json()[-1]["event_type"] == "review_reopened"


def test_review_action_rejects_reopen_from_non_terminal_state(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "reopen_review",
            "target_status": "viewed",
            "summary": "cannot reopen an unreviewed event",
        },
    )

    assert response.status_code == 400


def test_feedback_can_be_saved_to_sqlite_without_writing_fixture(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    fixture_feedback_path = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")
    before = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    event_id = client.get("/api/events").json()[0]["event_id"]
    report = client.get(f"/api/events/{event_id}/report").json()

    response = client.post(
        "/api/feedback",
        json={
            "event_id": event_id,
            "report_id": report["report_id"],
            "review_status": "confirmed",
            "actual_cause": "test cause",
            "final_action": "test action",
            "human_confirmation": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["review_status"] == "confirmed"

    records = client.get(f"/api/feedback?event_id={event_id}")
    assert records.status_code == 200
    assert records.json()[-1]["actual_cause"] == "test cause"

    timeline = client.get(f"/api/events/{event_id}/timeline")
    assert timeline.status_code == 200
    assert timeline.json()[-1]["event_type"] == "feedback_submitted"

    after = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    assert after == before


def _mark_viewed_and_confirm(client, event_id: str) -> None:
    viewed = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "mark_viewed",
            "target_status": "viewed",
            "summary": "engineer viewed the event",
        },
    )
    assert viewed.status_code == 200
    confirmed = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "confirm_assessment",
            "target_status": "confirmed",
            "summary": "engineer confirmed the assessment",
        },
    )
    assert confirmed.status_code == 200


def _submit_feedback(client, event_id: str) -> dict:
    report = client.get(f"/api/events/{event_id}/report").json()
    response = client.post(
        "/api/feedback",
        json={
            "event_id": event_id,
            "report_id": report["report_id"],
            "review_status": "confirmed",
            "actual_cause": "tool wear confirmed by field inspection",
            "final_action": "replace tool and inspect holder",
            "engineer_notes": "surface finish recovered after tool replacement",
            "human_confirmation": True,
        },
    )
    assert response.status_code == 200
    return response.json()


def test_case_draft_can_be_created_from_reviewed_event(tmp_path, monkeypatch) -> None:
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _mark_viewed_and_confirm(client, event_id)
    feedback = _submit_feedback(client, event_id)

    response = client.post(f"/api/events/{event_id}/case-draft")

    assert response.status_code == 200
    body = response.json()
    assert body["source_event_id"] == event_id
    assert body["source_report_id"] == feedback["report_id"]
    assert body["review_status"] == "confirmed"
    assert body["confirmed_cause"] == "tool wear confirmed by field inspection"
    assert body["final_action"] == "replace tool and inspect holder"
    assert body["case_status"] == "draft"
    assert db_path.exists()


def test_case_draft_rejects_duplicate_source_event(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _mark_viewed_and_confirm(client, event_id)
    _submit_feedback(client, event_id)

    first = client.post(f"/api/events/{event_id}/case-draft")
    assert first.status_code == 200

    second = client.post(f"/api/events/{event_id}/case-draft")
    assert second.status_code == 409


def test_cases_can_be_listed_read_and_updated(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _mark_viewed_and_confirm(client, event_id)
    _submit_feedback(client, event_id)
    created_response = client.post(f"/api/events/{event_id}/case-draft")
    assert created_response.status_code == 200
    created = created_response.json()

    listed = client.get("/api/cases")
    detail = client.get(f"/api/cases/{created['case_id']}")
    updated = client.patch(
        f"/api/cases/{created['case_id']}",
        json={
            "title": "Confirmed tool wear case",
            "applicability_notes": "Applies to rough milling with tool life above 80%.",
            "case_status": "active",
        },
    )

    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert detail.status_code == 200
    assert detail.json()["case_id"] == created["case_id"]
    assert updated.status_code == 200
    assert updated.json()["title"] == "Confirmed tool wear case"
    assert updated.json()["case_status"] == "active"


def _insert_case(
    db_path: Path,
    *,
    case_id: str,
    source_event_id: str,
    source_report_id: str,
    anomaly_type: str,
    machine_id: str,
    component_id: str,
    review_status: str = "confirmed",
    case_status: str = "draft",
    updated_at: str = "2026-05-31T10:00:00+00:00",
) -> None:
    with sqlite3.connect(db_path) as conn:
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
                case_id,
                source_event_id,
                source_report_id,
                anomaly_type,
                machine_id,
                component_id,
                review_status,
                f"{case_id} title",
                f"{anomaly_type} symptoms",
                f"{case_id} cause",
                f"{case_id} action",
                '["EVID-001"]',
                "",
                case_status,
                "2026-05-31T09:00:00+00:00",
                updated_at,
            ),
        )


def test_similar_cases_returns_empty_list_when_case_base_is_empty(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.get(f"/api/events/{event_id}/similar-cases")

    assert response.status_code == 200
    assert response.json() == []


def test_similar_cases_are_ranked_with_reasons_and_exclude_same_source(tmp_path, monkeypatch) -> None:
    client, db_path = make_client(tmp_path, monkeypatch)
    events = client.get("/api/events").json()
    target = events[0]
    other = events[1]
    client.get("/api/review-state")
    _insert_case(
        db_path,
        case_id="CASE-same-source",
        source_event_id=target["event_id"],
        source_report_id="RPT-same-source",
        anomaly_type=target["event_type"],
        machine_id=target["machine_id"],
        component_id=target["component_id"],
        case_status="active",
        updated_at="2026-05-31T10:03:00+00:00",
    )
    _insert_case(
        db_path,
        case_id="CASE-best",
        source_event_id="legacy-event-001",
        source_report_id="RPT-best",
        anomaly_type=target["event_type"],
        machine_id=target["machine_id"],
        component_id=target["component_id"],
        case_status="active",
        updated_at="2026-05-31T10:02:00+00:00",
    )
    _insert_case(
        db_path,
        case_id="CASE-component-only",
        source_event_id=other["event_id"],
        source_report_id="RPT-component",
        anomaly_type=other["event_type"],
        machine_id=other["machine_id"],
        component_id=other["component_id"],
        case_status="draft",
        updated_at="2026-05-31T10:01:00+00:00",
    )

    response = client.get(f"/api/events/{target['event_id']}/similar-cases")

    assert response.status_code == 200
    body = response.json()
    assert [item["case_id"] for item in body] == ["CASE-best", "CASE-component-only"]
    assert body[0]["score"] == 90
    assert body[0]["match_reasons"] == [
        "same anomaly_type (+50)",
        "same component_id (+20)",
        "same machine_id (+10)",
        "active case_status (+10)",
    ]
    assert body[1]["score"] == 30


def test_similar_cases_unknown_event_returns_404(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/events/does-not-exist/similar-cases")

    assert response.status_code == 404


def test_similar_cases_does_not_write_fixture_feedback(tmp_path, monkeypatch) -> None:
    client, db_path = make_client(tmp_path, monkeypatch)
    fixture_feedback_path = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")
    before = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    event = client.get("/api/events").json()[0]
    client.get("/api/review-state")
    _insert_case(
        db_path,
        case_id="CASE-fixture-check",
        source_event_id="legacy-event-fixture-check",
        source_report_id="RPT-fixture-check",
        anomaly_type=event["event_type"],
        machine_id=event["machine_id"],
        component_id=event["component_id"],
    )

    response = client.get(f"/api/events/{event['event_id']}/similar-cases")

    assert response.status_code == 200
    after = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    assert after == before


def test_candidate_report_schema_is_initialized(tmp_path, monkeypatch) -> None:
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.get(f"/api/events/{event_id}/candidate-reports")

    assert response.status_code == 200
    assert response.json() == []
    with sqlite3.connect(db_path) as conn:
        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(candidate_reports)").fetchall()
        }
    assert {
        "candidate_report_id",
        "event_id",
        "source_report_id",
        "generator_name",
        "evidence_refs",
        "candidate_status",
        "created_at",
    }.issubset(columns)


def test_candidate_provider_config_defaults_to_live_disabled(monkeypatch) -> None:
    from backend.app.services.candidate_provider import load_candidate_provider_config

    monkeypatch.delenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", raising=False)
    monkeypatch.delenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", raising=False)
    monkeypatch.delenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", raising=False)
    monkeypatch.delenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_TIMEOUT_SECONDS", raising=False)

    config = load_candidate_provider_config()

    assert config.provider_name == "deterministic_local_v1"
    assert config.live_provider_enabled is False
    assert config.fallback_provider_name == "deterministic_local_v1"
    assert config.timeout_seconds == 30


def test_candidate_provider_config_parses_live_gate_and_timeout(monkeypatch) -> None:
    from backend.app.services.candidate_provider import load_candidate_provider_config

    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_success_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_TIMEOUT_SECONDS", "not-an-int")

    config = load_candidate_provider_config()

    assert config.provider_name == "fake_success_v1"
    assert config.live_provider_enabled is True
    assert config.fallback_provider_name is None
    assert config.timeout_seconds == 30


def test_provider_validation_removes_unknown_evidence_and_adds_safety_note() -> None:
    from backend.app.services.candidate_provider import (
        MANDATORY_SAFETY_NOTE,
        CandidateProviderResult,
        validate_provider_result,
    )

    result = validate_provider_result(
        CandidateProviderResult(
            generator_name="fake_success_v1",
            title="  Candidate title  ",
            summary="Candidate summary",
            evidence_refs=["EV-allowed", "EV-unknown"],
            missing_information=["  Confirm bearing inspection.  ", ""],
            safety_notes=[],
        ),
        {"EV-allowed"},
    )

    assert result.title == "Candidate title"
    assert result.evidence_refs == ["EV-allowed"]
    assert result.missing_information == ["Confirm bearing inspection."]
    assert result.safety_notes == [MANDATORY_SAFETY_NOTE]


def test_live_disabled_ignores_fake_provider_and_records_disabled_fallback(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    def fail_if_called(self, request):  # pragma: no cover - should never be called
        raise AssertionError("fake provider was called while live mode was disabled")

    monkeypatch.setattr(candidate_provider.FakeSuccessProvider, "generate", fail_if_called)
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_success_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "false")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_mode"] == "deterministic"
    assert body["provider_status"] == "disabled_fallback"
    assert body["fallback_used"] is True
    assert body["provider_audit_id"]
    rows = _provider_run_rows(db_path)
    assert len(rows) == 1
    assert rows[0]["provider_name"] == "fake_success_v1"
    assert rows[0]["status"] == "disabled_fallback"
    assert rows[0]["fallback_used"] == 1


def test_fake_candidate_provider_success_creates_draft_with_audit(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_success_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["candidate_status"] == "draft"
    assert body["generator_name"] == "fake_success_v1"
    assert body["provider_mode"] == "live"
    assert body["provider_status"] == "succeeded"
    assert body["fallback_used"] is False
    assert body["provider_audit_id"]
    assert "review-support material only" in " ".join(body["safety_notes"])

    rows = _provider_run_rows(db_path)
    assert len(rows) == 1
    assert rows[0]["event_id"] == event_id
    assert rows[0]["provider_name"] == "fake_success_v1"
    assert rows[0]["status"] == "succeeded"
    assert rows[0]["fallback_used"] == 0
    assert rows[0]["candidate_report_id"] == body["candidate_report_id"]
    assert rows[0]["request_fingerprint"]
    assert rows[0]["response_fingerprint"]


def test_fake_candidate_provider_failure_uses_deterministic_fallback(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_failure_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_mode"] == "deterministic"
    assert body["provider_status"] == "failed_fallback"
    assert body["fallback_used"] is True
    assert body["provider_audit_id"]

    rows = _provider_run_rows(db_path)
    assert len(rows) == 1
    assert rows[0]["provider_name"] == "fake_failure_v1"
    assert rows[0]["status"] == "failed_fallback"
    assert rows[0]["fallback_reason"] == "fake provider failure"
    assert rows[0]["error_code"] == "provider_error"


def test_fake_candidate_provider_failure_without_fallback_returns_503(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_failure_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 503
    assert "provider" in response.json()["detail"].lower()
    assert client.get(f"/api/events/{event_id}/candidate-reports").json() == []
    rows = _provider_run_rows(db_path)
    assert len(rows) == 1
    assert rows[0]["candidate_report_id"] is None
    assert rows[0]["status"] == "failed"


def test_provider_status_endpoint_reports_fake_only_readiness(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_success_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/provider/status")

    assert response.status_code == 200
    body = response.json()
    assert body["configured_provider"] == "fake_success_v1"
    assert body["live_provider_enabled"] is True
    assert body["fallback_provider"] == "deterministic_local_v1"
    assert body["real_provider_adapters_available"] is False
    assert body["network_model_calls_enabled"] is False
    assert body["supported_fake_providers"] == ["fake_success_v1", "fake_failure_v1"]
    assert "api" not in " ".join(body.keys()).lower()


def test_event_provider_runs_endpoint_returns_sanitized_audit_rows(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_success_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()

    response = client.get(f"/api/events/{event_id}/provider-runs")

    assert response.status_code == 200
    rows = response.json()
    assert len(rows) == 1
    row = rows[0]
    assert row["provider_run_id"] == created["provider_audit_id"]
    assert row["candidate_report_id"] == created["candidate_report_id"]
    assert row["provider_name"] == "fake_success_v1"
    assert row["status"] == "succeeded"
    assert row["fallback_used"] is False
    assert row["request_fingerprint"]
    assert row["response_fingerprint"]
    assert "raw_request" not in row
    assert "raw_response" not in row


def test_provider_runs_endpoint_filters_audit_rows(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _seed_provider_audit_rows(client, monkeypatch, event_id)

    failed = client.get(f"/api/events/{event_id}/provider-runs?status=failed_fallback")
    provider_error = client.get(f"/api/events/{event_id}/provider-runs?error_code=provider_error")
    fake_failure = client.get(f"/api/events/{event_id}/provider-runs?provider_name=fake_failure_v1")
    latest = client.get(f"/api/events/{event_id}/provider-runs?limit=1")

    assert failed.status_code == 200
    assert {row["error_code"] for row in failed.json()} == {"provider_error", "missing_secret"}
    assert provider_error.status_code == 200
    assert [row["provider_name"] for row in provider_error.json()] == ["fake_failure_v1"]
    assert fake_failure.status_code == 200
    assert [row["status"] for row in fake_failure.json()] == ["failed_fallback"]
    assert latest.status_code == 200
    assert len(latest.json()) == 1
    assert latest.json()[0]["provider_name"] == "real_provider_v1"
    assert "raw_request" not in str(failed.json())
    assert "raw_response" not in str(failed.json())
    assert "api_key" not in str(failed.json())
    assert "Authorization" not in str(failed.json())
    assert "test-key" not in str(failed.json())


def test_provider_runs_markdown_export_is_sanitized_and_filterable(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _seed_provider_audit_rows(client, monkeypatch, event_id)

    response = client.get(f"/api/events/{event_id}/provider-runs/markdown?error_code=provider_error")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    assert "attachment" in response.headers["content-disposition"]
    assert "# Provider Audit" in response.text
    assert "provider_run_id" in response.text
    assert "fake_failure_v1" in response.text
    assert "provider_error" in response.text
    assert "request_fingerprint" in response.text
    assert "raw_request" not in response.text
    assert "raw_response" not in response.text
    assert "api_key" not in response.text
    assert "Authorization" not in response.text
    assert "test-key" not in response.text


def test_candidate_provider_run_endpoint_returns_fallback_audit(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_failure_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()

    response = client.get(f"/api/candidate-reports/{created['candidate_report_id']}/provider-run")

    assert response.status_code == 200
    body = response.json()
    assert body["provider_run_id"] == created["provider_audit_id"]
    assert body["provider_name"] == "fake_failure_v1"
    assert body["status"] == "failed_fallback"
    assert body["fallback_used"] is True
    assert body["fallback_reason"] == "fake provider failure"
    assert body["error_code"] == "provider_error"


def test_provider_runs_unknown_event_returns_404(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/events/does-not-exist/provider-runs")

    assert response.status_code == 404


def test_real_provider_transport_is_not_used_when_live_disabled(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    class ExplodingTransport:
        def complete_json(self, payload, timeout_seconds):
            raise AssertionError("transport should not be called")

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: ExplodingTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "false")
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    assert response.json()["generator_name"] == "deterministic_local_v1"
    assert response.json()["provider_status"] == "disabled_fallback"


def test_real_provider_missing_secret_uses_deterministic_fallback(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.delenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_status"] == "failed_fallback"
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "missing_secret"
    assert rows[0]["fallback_reason"] == "missing provider API key"


def test_real_provider_requires_manual_smoke_flag_before_transport(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.delenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", raising=False)
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_status"] == "failed_fallback"
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "manual_live_smoke_disabled"
    assert rows[0]["fallback_reason"] == "manual live smoke flag is not enabled"


def test_real_provider_timeout_maps_to_failed_fallback(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    class TimeoutTransport:
        def complete_json(self, payload, timeout_seconds):
            raise TimeoutError("provider timed out")

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: TimeoutTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "provider_timeout"


def test_real_provider_invalid_response_maps_to_failed_fallback(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    class InvalidTransport:
        def complete_json(self, payload, timeout_seconds):
            return {"unexpected": "shape"}

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: InvalidTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "provider_invalid_response"


def test_real_provider_mocked_success_creates_draft_with_sanitized_audit(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    class SuccessTransport:
        def complete_json(self, payload, timeout_seconds):
            assert "api_key" not in payload
            return {
                "title": "Real provider draft",
                "summary": "Mocked real provider summary.",
                "evidence_refs": list(payload["allowed_evidence_ids"][:1]),
                "missing_information": ["Confirm with engineer."],
                "safety_notes": [],
            }

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: SuccessTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "real_provider_v1"
    assert body["provider_status"] == "succeeded"
    assert body["fallback_used"] is False
    rows = _provider_run_rows(db_path)
    assert rows[0]["provider_name"] == "real_provider_v1"
    assert rows[0]["response_fingerprint"]
    assert "test-key" not in str(rows[0])


def test_provider_status_reports_real_adapter_without_secret_leak(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/provider/status")

    assert response.status_code == 200
    body = response.json()
    assert body["configured_provider"] == "real_provider_v1"
    assert body["real_provider_adapters_available"] is True
    assert body["network_model_calls_enabled"] is False
    assert "api_key" not in body
    assert "test-key" not in str(body)


def test_provider_status_reports_phase2_5_readiness_flags_without_secret_leak(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/provider/status")

    assert response.status_code == 200
    body = response.json()
    assert body["adapter_available"] is True
    assert body["live_mode_enabled"] is True
    assert body["secret_present"] is True
    assert body["base_url_present"] is True
    assert body["model_present"] is True
    assert body["manual_smoke_flag_enabled"] is True
    assert body["network_call_allowed"] is True
    assert body["readiness_blockers"] == []
    assert "test-key" not in str(body)
    assert "api_key" not in body


def test_provider_status_reports_phase2_5_missing_readiness_reasons(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.delenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "")
    monkeypatch.delenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", raising=False)
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/provider/status")

    assert response.status_code == 200
    body = response.json()
    assert body["adapter_available"] is True
    assert body["live_mode_enabled"] is True
    assert body["secret_present"] is False
    assert body["base_url_present"] is False
    assert body["model_present"] is False
    assert body["manual_smoke_flag_enabled"] is False
    assert body["network_call_allowed"] is False
    assert body["readiness_blockers"] == [
        "missing_secret",
        "missing_base_url",
        "missing_model",
        "manual_live_smoke_disabled",
    ]
    assert "api_key" not in body


def test_real_provider_requires_explicit_manual_smoke_endpoint(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    class ExplodingTransport:
        def complete_json(self, payload, timeout_seconds):
            raise AssertionError("normal candidate endpoint should not use live transport")

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: ExplodingTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_status"] == "failed_fallback"
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "manual_live_smoke_disabled"
    assert rows[0]["fallback_reason"] == "manual live smoke endpoint was not used"


def test_manual_provider_smoke_endpoint_requires_manual_flag_before_transport(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.delenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", raising=False)
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_status"] == "failed_fallback"
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "manual_live_smoke_disabled"
    assert rows[0]["fallback_reason"] == "manual live smoke flag is not enabled"


def test_manual_provider_smoke_endpoint_mocked_success_creates_draft(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    class SuccessTransport:
        def complete_json(self, payload, timeout_seconds):
            assert "api_key" not in payload
            return {
                "title": "Manual smoke draft",
                "summary": "Mocked manual smoke provider summary.",
                "evidence_refs": list(payload["allowed_evidence_ids"][:1]),
                "missing_information": ["Confirm with engineer."],
                "safety_notes": [],
            }

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: SuccessTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "real_provider_v1"
    assert body["title"] == "Manual smoke draft"
    assert body["candidate_status"] == "draft"
    assert body["provider_status"] == "succeeded"
    assert body["fallback_used"] is False
    rows = _provider_run_rows(db_path)
    assert rows[0]["provider_name"] == "real_provider_v1"
    assert rows[0]["status"] == "succeeded"
    assert "test-key" not in str(rows[0])


def test_manual_provider_smoke_endpoint_limits_one_attempt_per_event_before_transport(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    calls = {"count": 0}

    class SuccessTransport:
        def complete_json(self, payload, timeout_seconds):
            calls["count"] += 1
            return {
                "title": "Manual smoke draft",
                "summary": "Mocked manual smoke provider summary.",
                "evidence_refs": list(payload["allowed_evidence_ids"][:1]),
                "missing_information": ["Confirm with engineer."],
                "safety_notes": [],
            }

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: SuccessTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    first = client.post(f"/api/events/{event_id}/provider-smoke-test")
    second = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert first.status_code == 200
    assert second.status_code == 429
    assert calls["count"] == 1
    rows = _provider_run_rows(db_path)
    manual_rows = [row for row in rows if row["trigger_source"] == "manual_smoke"]
    assert len(manual_rows) == 1
    assert manual_rows[0]["status"] == "succeeded"


def test_normal_candidate_fallback_does_not_consume_manual_smoke_limit(tmp_path, monkeypatch) -> None:
    from backend.app.services import candidate_provider

    class SuccessTransport:
        def complete_json(self, payload, timeout_seconds):
            return {
                "title": "Manual smoke draft",
                "summary": "Mocked manual smoke provider summary.",
                "evidence_refs": list(payload["allowed_evidence_ids"][:1]),
                "missing_information": ["Confirm with engineer."],
                "safety_notes": [],
            }

    monkeypatch.setattr(candidate_provider, "real_provider_transport_factory", lambda: SuccessTransport())
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL", "https://provider.invalid")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "mock-model")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    normal = client.post(f"/api/events/{event_id}/candidate-report")
    smoke = client.post(f"/api/events/{event_id}/provider-smoke-test")

    assert normal.status_code == 200
    assert normal.json()["provider_status"] == "failed_fallback"
    assert smoke.status_code == 200
    rows = _provider_run_rows(db_path)
    trigger_sources = [row["trigger_source"] for row in rows]
    assert trigger_sources == ["candidate_report", "manual_smoke"]
    assert {row["error_code"] for row in rows} == {"manual_live_smoke_disabled", None}


def test_manual_provider_smoke_endpoint_unknown_event_returns_404(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.post("/api/events/does-not-exist/provider-smoke-test")

    assert response.status_code == 404


def test_candidate_report_can_be_generated_with_evidence_refs_and_timeline(tmp_path, monkeypatch) -> None:
    client, db_path = make_client(tmp_path, monkeypatch)
    events = client.get("/api/events").json()
    target = events[0]
    other = events[1]
    client.get("/api/review-state")
    _insert_case(
        db_path,
        case_id="CASE-candidate-context",
        source_event_id=other["event_id"],
        source_report_id="RPT-candidate-context",
        anomaly_type=target["event_type"],
        machine_id=target["machine_id"],
        component_id=target["component_id"],
        case_status="active",
    )
    report = client.get(f"/api/events/{target['event_id']}/report").json()
    evidence = client.get(f"/api/events/{target['event_id']}/evidence").json()

    response = client.post(f"/api/events/{target['event_id']}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["event_id"] == target["event_id"]
    assert body["source_report_id"] == report["report_id"]
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["candidate_status"] == "draft"
    assert body["evidence_refs"] == [item["evidence_id"] for item in evidence]
    assert "CASE-candidate-context title" in body["summary"]
    assert body["safety_notes"] == [
        "Candidate draft only; engineer review is required.",
        "Does not replace the frozen report or final safety review.",
        "Does not connect to or control CNC/PLC/SCADA equipment.",
    ]

    listed = client.get(f"/api/events/{target['event_id']}/candidate-reports")
    assert listed.status_code == 200
    assert [item["candidate_report_id"] for item in listed.json()] == [body["candidate_report_id"]]

    timeline = client.get(f"/api/events/{target['event_id']}/timeline")
    assert timeline.status_code == 200
    assert timeline.json()[-1]["event_type"] == "candidate_report_generated"


def test_candidate_report_unknown_event_returns_404(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)

    listed = client.get("/api/events/does-not-exist/candidate-reports")
    generated = client.post("/api/events/does-not-exist/candidate-report")

    assert listed.status_code == 404
    assert generated.status_code == 404


def test_candidate_report_generation_does_not_write_fixture_feedback(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    fixture_feedback_path = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")
    before = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    after = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    assert after == before


def test_runtime_state_reset_does_not_break_candidate_report_generation(tmp_path, monkeypatch) -> None:
    from fastapi.testclient import TestClient

    from scripts.reset_runtime_state import reset_runtime_state

    db_path = tmp_path / "review_state.db"
    monkeypatch.setenv("INDUSTRIAL_MVP_REVIEW_DB", str(db_path))
    with TestClient(create_app()) as client:
        event_id = client.get("/api/events").json()[0]["event_id"]
        first = client.post(f"/api/events/{event_id}/candidate-report")
        assert first.status_code == 200

    result = reset_runtime_state(db_path)
    assert result["removed"] == [str(db_path)]

    with TestClient(create_app()) as client:
        after_reset = client.post(f"/api/events/{event_id}/candidate-report")

    assert after_reset.status_code == 200
    assert after_reset.json()["event_id"] == event_id


def test_candidate_report_can_be_marked_reviewed_with_timeline(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()

    response = client.patch(
        f"/api/candidate-reports/{created['candidate_report_id']}",
        json={"candidate_status": "reviewed"},
    )

    assert response.status_code == 200
    assert response.json()["candidate_status"] == "reviewed"
    listed = client.get(f"/api/events/{event_id}/candidate-reports")
    assert listed.status_code == 200
    assert listed.json()[0]["candidate_status"] == "reviewed"
    timeline = client.get(f"/api/events/{event_id}/timeline")
    assert timeline.status_code == 200
    assert timeline.json()[-1]["event_type"] == "candidate_report_reviewed"


def test_candidate_report_review_metadata_is_recorded_without_changing_event_review_state(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()
    before_state = client.get(f"/api/review-state/{event_id}").json()

    response = client.patch(
        f"/api/candidate-reports/{created['candidate_report_id']}",
        json={
            "candidate_status": "reviewed",
            "quality_usefulness": "useful",
            "evidence_alignment": "aligned",
            "missing_or_wrong_points": "No missing evidence found.",
            "engineer_notes": "Ready for handoff review.",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["candidate_status"] == "reviewed"
    assert body["quality_usefulness"] == "useful"
    assert body["evidence_alignment"] == "aligned"
    assert body["missing_or_wrong_points"] == "No missing evidence found."
    assert body["engineer_notes"] == "Ready for handoff review."
    assert body["reviewed_at"]
    after_state = client.get(f"/api/review-state/{event_id}").json()
    assert after_state["current_status"] == before_state["current_status"]
    timeline = client.get(f"/api/events/{event_id}/timeline")
    assert timeline.status_code == 200
    assert timeline.json()[-1]["event_type"] == "candidate_report_reviewed"


def test_candidate_report_can_be_rejected_without_writing_fixture(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    fixture_feedback_path = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")
    before = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()

    response = client.patch(
        f"/api/candidate-reports/{created['candidate_report_id']}",
        json={"candidate_status": "rejected"},
    )

    assert response.status_code == 200
    assert response.json()["candidate_status"] == "rejected"
    timeline = client.get(f"/api/events/{event_id}/timeline")
    assert timeline.status_code == 200
    assert timeline.json()[-1]["event_type"] == "candidate_report_rejected"
    after = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    assert after == before


def test_candidate_report_rejection_metadata_is_recorded_without_writing_fixture(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    fixture_feedback_path = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")
    before = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()

    response = client.patch(
        f"/api/candidate-reports/{created['candidate_report_id']}",
        json={
            "candidate_status": "rejected",
            "quality_usefulness": "not_useful",
            "evidence_alignment": "misaligned",
            "missing_or_wrong_points": "Evidence ref did not support the cause.",
            "engineer_notes": "Reject this draft.",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["candidate_status"] == "rejected"
    assert body["quality_usefulness"] == "not_useful"
    assert body["evidence_alignment"] == "misaligned"
    assert body["missing_or_wrong_points"] == "Evidence ref did not support the cause."
    assert body["engineer_notes"] == "Reject this draft."
    assert body["reviewed_at"]
    after = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    assert after == before


def test_candidate_report_review_rejects_unknown_candidate(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.patch(
        "/api/candidate-reports/does-not-exist",
        json={"candidate_status": "reviewed"},
    )

    assert response.status_code == 404


def test_candidate_report_review_rejects_illegal_transition(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()
    first = client.patch(
        f"/api/candidate-reports/{created['candidate_report_id']}",
        json={"candidate_status": "reviewed"},
    )
    assert first.status_code == 200

    second = client.patch(
        f"/api/candidate-reports/{created['candidate_report_id']}",
        json={"candidate_status": "rejected"},
    )

    assert second.status_code == 400


def test_candidate_report_can_be_exported_as_markdown_without_writing_fixture(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    fixture_feedback_path = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")
    before = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()

    response = client.get(f"/api/candidate-reports/{created['candidate_report_id']}/markdown")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    assert "attachment" in response.headers["content-disposition"]
    assert created["candidate_report_id"] in response.headers["content-disposition"]
    assert response.text.startswith(f"# {created['title']}\n")
    assert f"- Candidate report ID: `{created['candidate_report_id']}`" in response.text
    assert f"- Event ID: `{event_id}`" in response.text
    assert "## Summary\n" in response.text
    assert created["summary"] in response.text
    assert "## Safety Notes\n" in response.text
    assert "Does not connect to or control CNC/PLC/SCADA equipment." in response.text
    after = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    assert after == before


def test_candidate_report_markdown_export_records_sanitized_audit_summary(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    created = client.post(f"/api/events/{event_id}/candidate-report").json()
    reviewed = client.patch(
        f"/api/candidate-reports/{created['candidate_report_id']}",
        json={
            "candidate_status": "reviewed",
            "quality_usefulness": "useful",
            "evidence_alignment": "aligned",
            "missing_or_wrong_points": "No missing evidence found.",
            "engineer_notes": "Ready for handoff review.",
        },
    )
    assert reviewed.status_code == 200

    response = client.get(f"/api/candidate-reports/{created['candidate_report_id']}/markdown")

    assert response.status_code == 200
    assert "## Engineer Candidate Review" in response.text
    assert "useful" in response.text
    assert "aligned" in response.text
    assert "Ready for handoff review." in response.text
    assert "raw_prompt" not in response.text
    assert "raw_response" not in response.text
    assert "api_key" not in response.text
    assert "Authorization" not in response.text
    assert "test-key" not in response.text
    listed = client.get(f"/api/events/{event_id}/candidate-reports")
    assert listed.status_code == 200
    export_records = listed.json()[0]["export_records"]
    assert len(export_records) == 1
    assert export_records[0]["export_format"] == "markdown"
    assert export_records[0]["export_scope"] == "candidate_report"
    assert export_records[0]["sanitized"] is True
    assert export_records[0]["exported_at"]


def test_candidate_report_markdown_export_unknown_candidate_returns_404(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/candidate-reports/does-not-exist/markdown")

    assert response.status_code == 404


def test_phase2_6_frontend_exposes_manual_smoke_operator_controls() -> None:
    app_js = Path("backend/app/static/app.js").read_text(encoding="utf-8")

    assert "/provider-smoke-test" in app_js
    assert "runManualProviderSmoke" in app_js
    assert "manualSmokeButton" in app_js
    assert "network_call_allowed" in app_js
    assert "manual_smoke_flag_enabled" in app_js
    assert "readiness_blockers" in app_js
    assert "does not control equipment" in app_js
    assert "does not store raw prompts, raw responses, API keys, or Authorization headers" in app_js


def test_phase2_7_frontend_exposes_provider_audit_filters_and_failure_labels() -> None:
    app_js = Path("backend/app/static/app.js").read_text(encoding="utf-8")

    assert "providerRunFilters" in app_js
    assert "renderProviderRunFilters" in app_js
    assert "providerFailureLabel" in app_js
    assert "provider-runs/markdown" in app_js
    assert "error_code" in app_js
    assert "provider_name" in app_js


def test_phase2_8_frontend_exposes_candidate_quality_review_and_export_audit() -> None:
    app_js = Path("backend/app/static/app.js").read_text(encoding="utf-8")

    assert "candidateQualityReview" in app_js
    assert "quality_usefulness" in app_js
    assert "evidence_alignment" in app_js
    assert "missing_or_wrong_points" in app_js
    assert "engineer_notes" in app_js
    assert "export_records" in app_js
    assert "Download Markdown" in app_js


def test_phase2_9_frontend_exposes_provider_trigger_source() -> None:
    app_js = Path("backend/app/static/app.js").read_text(encoding="utf-8")

    assert "trigger_source" in app_js
    assert "Manual smoke limit" in app_js


def test_phase2_10_delivery_package_documents_final_handoff() -> None:
    paths = [
        Path("docs/phase2_10_final_handoff_and_delivery_package.md"),
        Path("docs/provider_runbook.md"),
        Path("docs/phase3_entry_questions.md"),
        Path("docs/phase2_demo_script.md"),
    ]

    for path in paths:
        assert path.exists(), f"{path} is missing"

    combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    required_text = [
        "Phase 2.10",
        "provider runbook",
        "Phase 3 entry questions",
        "pytest -q",
        "node --check backend\\app\\static\\app.js",
        "F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48",
        "No real CNC/PLC/SCADA integration",
        "Default tests must not call a real provider",
    ]
    for text in required_text:
        assert text in combined


def test_phase3_1_release_and_operations_readiness_is_planning_only() -> None:
    paths = [
        Path("docs/phase3_1_release_and_operations_readiness.md"),
        Path("docs/phase3_entry_questions.md"),
        Path("docs/provider_runbook.md"),
        Path("docs/safety_boundaries.md"),
        Path("README.md"),
    ]

    for path in paths:
        assert path.exists(), f"{path} is missing"

    combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    required_text = [
        "Phase 3.1",
        "Release And Operations Readiness",
        "v0.2.0-phase2-complete",
        "planning",
        "Default tests must not call a real provider",
        "Do not connect real CNC/PLC/SCADA",
        "No real CNC/PLC/SCADA integration",
        "No automatic shutdown",
        "No automatic machining-parameter changes",
        "No OPC-UA/MQTT",
        "No MES/ERP/CMMS",
        "No LangGraph",
        "does not add provider execution paths",
    ]
    for text in required_text:
        assert text in combined


def test_phase3_1_1_release_readiness_checklist_is_executable() -> None:
    path = Path("docs/phase3_1_1_release_readiness_checklist.md")

    assert path.exists(), f"{path} is missing"

    text = path.read_text(encoding="utf-8")
    required_text = [
        "Phase 3.1.1",
        "Release Readiness Checklist",
        "v0.2.0-phase2-complete",
        "configured_provider=deterministic_local_v1",
        "network_call_allowed=False",
        "pytest -q",
        "node --check backend\\app\\static\\app.js",
        "Get-FileHash -Algorithm SHA256",
        "sensitive-information scan",
        "F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48",
        "Rollback",
        "No real CNC/PLC/SCADA integration",
        "Default tests must not call a real provider",
    ]
    for required in required_text:
        assert required in text


def test_phase3_1_2_operations_runbook_closeout_preserves_provider_boundary() -> None:
    paths = [
        Path("docs/phase3_1_2_operations_runbook_closeout.md"),
        Path("docs/provider_runbook.md"),
    ]

    for path in paths:
        assert path.exists(), f"{path} is missing"

    combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    required_text = [
        "Phase 3.1.2",
        "Operations Runbook Closeout",
        "Default startup",
        "Pre-demo checks",
        "Manual smoke prerequisites",
        "Failure interpretation",
        "Rollback conditions",
        "manual real-provider smoke remains outside default verification",
        "missing_secret",
        "provider_timeout",
        "provider_unavailable",
        "No automatic shutdown",
        "Default tests must not call a real provider",
    ]
    for required in required_text:
        assert required in combined


def test_phase3_1_3_release_candidate_evidence_package_records_gate() -> None:
    paths = [
        Path("docs/phase3_1_3_release_candidate_evidence_package.md"),
        Path("docs/phase3_1_release_and_operations_readiness.md"),
    ]

    for path in paths:
        assert path.exists(), f"{path} is missing"

    combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    required_text = [
        "Phase 3.1.3",
        "Release Candidate Evidence Package",
        "Verification Results",
        "Risk List",
        "Deferred Decisions",
        "Next-Stage Entry Criteria",
        "v0.2.0-phase2-complete",
        "pytest -q",
        "sensitive-information scan",
        "No provider execution path",
        "Default tests must not call a real provider",
    ]
    for required in required_text:
        assert required in combined


def test_phase3_2_1_provider_approval_and_ownership_gates_expansion() -> None:
    path = Path("docs/phase3_2_1_provider_approval_and_ownership.md")

    assert path.exists(), f"{path} is missing"

    text = path.read_text(encoding="utf-8")
    required_text = [
        "Phase 3.2.1",
        "Provider Approval And Ownership",
        "explicit approval record",
        "provider configuration owner",
        "secret rotation owner",
        "manual smoke approval owner",
        "broader real-provider operation",
        "no provider expansion is approved",
        "Default tests must not call a real provider",
        "No real CNC/PLC/SCADA integration",
    ]
    for required in required_text:
        assert required in text


def test_phase3_2_2_audit_security_retention_policy_keeps_sanitized_boundary() -> None:
    path = Path("docs/phase3_2_2_audit_security_and_retention_policy.md")

    assert path.exists(), f"{path} is missing"

    text = path.read_text(encoding="utf-8")
    required_text = [
        "Phase 3.2.2",
        "Audit Security And Retention Policy",
        "retention window",
        "metadata/fingerprint-only",
        "raw prompts",
        "raw responses",
        "API keys",
        "Authorization headers",
        "secrets",
        "sensitive-information scan",
        "fixture hash",
        "Default tests must not call a real provider",
    ]
    for required in required_text:
        assert required in text


def test_phase3_2_3_provider_operations_policy_keeps_manual_smoke_only() -> None:
    path = Path("docs/phase3_2_3_provider_operations_policy.md")

    assert path.exists(), f"{path} is missing"

    text = path.read_text(encoding="utf-8")
    required_text = [
        "Phase 3.2.3",
        "Provider Operations Policy",
        "manual smoke remains the only real-provider execution path",
        "retries remain absent",
        "missing_secret",
        "provider_timeout",
        "provider_unavailable",
        "operator-facing remediation guidance",
        "No automatic shutdown",
        "No automatic machining-parameter changes",
        "No provider execution path is added",
    ]
    for required in required_text:
        assert required in text


def test_phase3_2_entry_questions_resolution_matrix_classifies_scope() -> None:
    paths = [
        Path("docs/phase3_2_entry_questions_resolution_matrix.md"),
        Path("docs/phase3_entry_questions.md"),
        Path("docs/safety_boundaries.md"),
    ]

    for path in paths:
        assert path.exists(), f"{path} is missing"

    combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    required_text = [
        "Phase 3.2 Entry Questions Resolution Matrix",
        "answered in Phase 3.2",
        "deferred with reason",
        "blocked pending explicit approval",
        "provider expansion",
        "industrial integration",
        "No real CNC/PLC/SCADA integration",
        "No OPC-UA/MQTT",
        "No MES/ERP/CMMS",
        "Default tests must not call a real provider",
    ]
    for required in required_text:
        assert required in combined


def test_runtime_state_reset_removes_sqlite_files_without_touching_fixtures(tmp_path) -> None:
    from scripts.reset_runtime_state import reset_runtime_state

    db_path = tmp_path / "review_state.db"
    sidecar_paths = [db_path, tmp_path / "review_state.db-wal", tmp_path / "review_state.db-shm"]
    for path in sidecar_paths:
        path.write_text(f"runtime file {path.name}", encoding="utf-8")
    fixture_feedback_path = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")
    before = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None

    result = reset_runtime_state(db_path)

    assert result["removed"] == [str(path) for path in sidecar_paths]
    assert result["backups"] == []
    assert all(not path.exists() for path in sidecar_paths)
    after = fixture_feedback_path.read_text(encoding="utf-8") if fixture_feedback_path.exists() else None
    assert after == before


def test_runtime_state_reset_can_backup_sqlite_files(tmp_path) -> None:
    from scripts.reset_runtime_state import reset_runtime_state

    db_path = tmp_path / "review_state.db"
    db_path.write_text("runtime db", encoding="utf-8")
    backup_dir = tmp_path / "backups"

    result = reset_runtime_state(db_path, backup=True, backup_dir=backup_dir)

    assert result["removed"] == [str(db_path)]
    assert len(result["backups"]) == 1
    assert not db_path.exists()
    backup_path = Path(result["backups"][0])
    assert backup_path.exists()
    assert backup_path.read_text(encoding="utf-8") == "runtime db"


def _provider_run_rows(db_path: Path) -> list[dict]:
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("SELECT * FROM candidate_provider_runs").fetchall()]


def _seed_provider_audit_rows(client, monkeypatch, event_id: str) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_success_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    assert client.post(f"/api/events/{event_id}/candidate-report").status_code == 200

    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "fake_failure_v1")
    assert client.post(f"/api/events/{event_id}/candidate-report").status_code == 200

    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.delenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert client.post(f"/api/events/{event_id}/provider-smoke-test").status_code == 200
