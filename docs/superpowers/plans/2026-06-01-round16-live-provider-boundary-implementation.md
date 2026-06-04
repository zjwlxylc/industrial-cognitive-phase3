# Round16 Live Provider Boundary Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Plan the fake-provider implementation boundary for future candidate report generation without connecting a real live provider.

**Architecture:** Keep `deterministic_local_v1` as the default candidate generator and put any provider behavior behind a narrow service boundary. The first implementation round after this plan must use fake adapters only, with explicit configuration gates, validation, audit records, and deterministic fallback.

**Tech Stack:** FastAPI, SQLite, Pydantic, static JavaScript, pytest, Node syntax check.

---

## File Structure

- Modify `tests/test_mvp_api.py`: add test-first coverage for disabled live mode, fake-provider success, fake-provider failure fallback, invalid provider output validation, fallback-disabled `503`, audit rows, and fixture non-write behavior.
- Modify `backend/app/schemas/review_state.py`: add additive candidate provider metadata fields to candidate report DTOs.
- Create `backend/app/services/candidate_provider.py`: define provider request/result types, the provider protocol, deterministic provider wrapper, fake success/failure adapters, validation helpers, and provider selection.
- Modify `backend/app/services/review_state_service.py`: route candidate creation through the provider boundary while preserving existing deterministic behavior by default.
- Modify `backend/app/adapters/sqlite_review_store.py`: add `candidate_provider_runs` runtime audit table and helper methods for recording provider attempts.
- Modify `backend/app/api/routes_candidate_reports.py`: keep the existing candidate-report API path and return additive provider metadata.
- Modify `backend/app/static/app.js`: display provider/fallback metadata only when returned by the backend.
- Modify docs after tests pass: `docs/api_contract.md`, `docs/migration_log.md`, `docs/mvp_acceptance_checklist.md`, `docs/safety_boundaries.md`, `docs/mvp_demo_script.md`, `README.md`, and `../docs/project_faq.md`.

## Non-Negotiable Constraints

- Do not add a real provider adapter in this implementation round.
- Do not add network calls, provider SDKs, API keys, secrets, or credential docs.
- Do not change the public candidate creation endpoint path.
- Do not let provider output change review state, feedback, case status, fixture files, or final safety review.
- Keep live provider mode explicitly opt-in and default off.
- Use fake provider adapters for all non-local provider tests.

## Task 1: Disabled Live Mode Tests

- [ ] **Step 1: Add a test proving default generation stays local**

Add this test in `tests/test_mvp_api.py`:

```python
def test_candidate_provider_default_is_deterministic_local_and_no_audit_required(
    client, tmp_path, monkeypatch
):
    db_path = tmp_path / "review_state.db"
    monkeypatch.setenv("INDUSTRIAL_MVP_REVIEW_DB", str(db_path))
    monkeypatch.delenv("INDUSTRIAL_MVP_CANDIDATE_PROVIDER", raising=False)
    monkeypatch.delenv("INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED", raising=False)

    event_id = "EVT-20260529-LONG-SPINDLE-TIMESERIES-001"
    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["candidate_status"] == "draft"
    assert body.get("provider_mode") in (None, "deterministic")
    assert body.get("fallback_used") in (None, False)
```

- [ ] **Step 2: Run the test and verify it passes before implementation**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_candidate_provider_default_is_deterministic_local_and_no_audit_required -q
```

Expected: PASS, because current deterministic behavior already exists.

## Task 2: Provider Metadata And Audit Tests

- [ ] **Step 1: Add fake-provider success test**

Add this test in `tests/test_mvp_api.py`:

```python
def test_fake_candidate_provider_success_creates_draft_with_audit(
    client, tmp_path, monkeypatch
):
    db_path = tmp_path / "review_state.db"
    monkeypatch.setenv("INDUSTRIAL_MVP_REVIEW_DB", str(db_path))
    monkeypatch.setenv("INDUSTRIAL_MVP_CANDIDATE_PROVIDER", "fake_success_v1")
    monkeypatch.setenv("INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED", "true")

    event_id = "EVT-20260529-LONG-SPINDLE-TIMESERIES-001"
    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["candidate_status"] == "draft"
    assert body["generator_name"] == "fake_success_v1"
    assert body["provider_mode"] == "live"
    assert body["provider_status"] == "succeeded"
    assert body["fallback_used"] is False
    assert body["provider_audit_id"]
```

- [ ] **Step 2: Run the test and verify it fails**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_fake_candidate_provider_success_creates_draft_with_audit -q
```

Expected before implementation: FAIL because provider metadata and fake provider selection do not exist.

- [ ] **Step 3: Add audit table assertions**

Add a small SQLite assertion helper in the test file:

```python
def _provider_run_rows(db_path):
    import sqlite3

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("SELECT * FROM candidate_provider_runs")]
```

Extend the fake-provider success test:

```python
    rows = _provider_run_rows(db_path)
    assert len(rows) == 1
    assert rows[0]["event_id"] == event_id
    assert rows[0]["provider_name"] == "fake_success_v1"
    assert rows[0]["status"] == "succeeded"
    assert rows[0]["fallback_used"] == 0
    assert rows[0]["candidate_report_id"] == body["candidate_report_id"]
```

Expected before implementation: FAIL because `candidate_provider_runs` does not exist.

## Task 3: Configuration Parser

- [ ] **Step 1: Create provider configuration code**

Create `backend/app/services/candidate_provider.py` with:

```python
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class CandidateProviderConfig:
    provider_name: str
    live_provider_enabled: bool
    fallback_provider_name: str | None
    timeout_seconds: int


def load_candidate_provider_config() -> CandidateProviderConfig:
    provider_name = os.getenv(
        "INDUSTRIAL_MVP_CANDIDATE_PROVIDER",
        "deterministic_local_v1",
    )
    live_enabled = (
        os.getenv("INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED", "false").strip().lower()
        == "true"
    )
    fallback_name = os.getenv(
        "INDUSTRIAL_MVP_LIVE_PROVIDER_FALLBACK",
        "deterministic_local_v1",
    )
    timeout_raw = os.getenv("INDUSTRIAL_MVP_LIVE_PROVIDER_TIMEOUT_SECONDS", "30")

    try:
        timeout_seconds = int(timeout_raw)
    except ValueError:
        timeout_seconds = 30

    return CandidateProviderConfig(
        provider_name=provider_name,
        live_provider_enabled=live_enabled,
        fallback_provider_name=fallback_name or None,
        timeout_seconds=max(1, timeout_seconds),
    )
```

- [ ] **Step 2: Add parser tests**

Add tests for default values, `true` live gate parsing, invalid timeout fallback to `30`, and empty fallback mapping to `None`.

- [ ] **Step 3: Run parser tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py -q
```

Expected after implementation: all tests that existed before this task still pass, plus parser tests pass.

## Task 4: Provider Interface And Fake Adapters

- [ ] **Step 1: Add provider request and result types**

Extend `backend/app/services/candidate_provider.py`:

```python
from typing import Protocol


@dataclass(frozen=True)
class CandidateProviderRequest:
    event_id: str
    source_report_id: str
    event_summary: str
    report_summary: str
    allowed_evidence_ids: tuple[str, ...]
    similar_case_titles: tuple[str, ...]
    safety_boundary: str


@dataclass(frozen=True)
class CandidateProviderResult:
    generator_name: str
    title: str
    summary: str
    evidence_refs: list[str]
    missing_information: list[str]
    safety_notes: list[str]


class CandidateReportProvider(Protocol):
    provider_name: str

    def generate(self, request: CandidateProviderRequest) -> CandidateProviderResult:
        ...
```

- [ ] **Step 2: Add fake adapters**

Add fake adapters:

```python
class FakeSuccessProvider:
    provider_name = "fake_success_v1"

    def generate(self, request: CandidateProviderRequest) -> CandidateProviderResult:
        return CandidateProviderResult(
            generator_name=self.provider_name,
            title=f"Provider draft for {request.event_id}",
            summary=f"Fake provider summary based on {request.report_summary}",
            evidence_refs=list(request.allowed_evidence_ids[:2]),
            missing_information=["Confirm by engineer inspection."],
            safety_notes=[request.safety_boundary],
        )


class FakeFailureProvider:
    provider_name = "fake_failure_v1"

    def generate(self, request: CandidateProviderRequest) -> CandidateProviderResult:
        raise RuntimeError("fake provider failure")
```

- [ ] **Step 3: Add provider lookup**

Add:

```python
def get_fake_provider(provider_name: str) -> CandidateReportProvider | None:
    if provider_name == "fake_success_v1":
        return FakeSuccessProvider()
    if provider_name == "fake_failure_v1":
        return FakeFailureProvider()
    return None
```

Do not add real provider names here.

## Task 5: Validation Gates

- [ ] **Step 1: Add output validation**

Add:

```python
MANDATORY_SAFETY_NOTE = (
    "Candidate report is review-support material only and does not replace "
    "engineer safety review or control any CNC/PLC/SCADA equipment."
)


def validate_provider_result(
    result: CandidateProviderResult,
    allowed_evidence_ids: set[str],
) -> CandidateProviderResult:
    title = result.title.strip()[:160]
    summary = result.summary.strip()
    if not title:
        raise ValueError("provider result title is required")
    if not summary:
        raise ValueError("provider result summary is required")

    evidence_refs = [ref for ref in result.evidence_refs if ref in allowed_evidence_ids]
    missing_information = [item.strip() for item in result.missing_information if item.strip()][:8]
    safety_notes = [item.strip() for item in result.safety_notes if item.strip()][:8]
    if MANDATORY_SAFETY_NOTE not in safety_notes:
        safety_notes.append(MANDATORY_SAFETY_NOTE)

    return CandidateProviderResult(
        generator_name=result.generator_name,
        title=title,
        summary=summary,
        evidence_refs=evidence_refs,
        missing_information=missing_information,
        safety_notes=safety_notes,
    )
```

- [ ] **Step 2: Add tests for invalid evidence refs and missing safety note**

Use a fake invalid provider in test setup or a unit-level call to `validate_provider_result`. Assert that unknown evidence IDs are removed and mandatory safety text is appended.

## Task 6: SQLite Audit Table

- [ ] **Step 1: Add schema initialization**

Modify `backend/app/adapters/sqlite_review_store.py` schema initialization:

```sql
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
    created_at TEXT NOT NULL
)
```

- [ ] **Step 2: Add audit insert/update helpers**

Add store methods that insert a provider run before persistence and update `candidate_report_id` after a candidate row is created. Store fingerprints only, never raw prompts, raw responses, API keys, or authorization headers.

- [ ] **Step 3: Run audit tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_fake_candidate_provider_success_creates_draft_with_audit -q
```

Expected after implementation: PASS.

## Task 7: Fallback Behavior

- [ ] **Step 1: Add fake failure fallback test**

Add:

```python
def test_fake_candidate_provider_failure_uses_deterministic_fallback(
    client, tmp_path, monkeypatch
):
    db_path = tmp_path / "review_state.db"
    monkeypatch.setenv("INDUSTRIAL_MVP_REVIEW_DB", str(db_path))
    monkeypatch.setenv("INDUSTRIAL_MVP_CANDIDATE_PROVIDER", "fake_failure_v1")
    monkeypatch.setenv("INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_MVP_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")

    event_id = "EVT-20260529-LONG-SPINDLE-TIMESERIES-001"
    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_status"] == "failed_fallback"
    assert body["fallback_used"] is True
    assert body["provider_audit_id"]
```

- [ ] **Step 2: Add fallback-disabled test**

Add:

```python
def test_fake_candidate_provider_failure_without_fallback_returns_503(
    client, tmp_path, monkeypatch
):
    db_path = tmp_path / "review_state.db"
    monkeypatch.setenv("INDUSTRIAL_MVP_REVIEW_DB", str(db_path))
    monkeypatch.setenv("INDUSTRIAL_MVP_CANDIDATE_PROVIDER", "fake_failure_v1")
    monkeypatch.setenv("INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_MVP_LIVE_PROVIDER_FALLBACK", "")

    event_id = "EVT-20260529-LONG-SPINDLE-TIMESERIES-001"
    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 503
    assert "provider" in response.json()["detail"].lower()
    assert client.get(f"/api/events/{event_id}/candidate-reports").json() == []
```

- [ ] **Step 3: Implement fallback in the service layer**

Route provider failure through deterministic local generation only when fallback is configured. The candidate row must make fallback visible with `provider_status = failed_fallback` and `fallback_used = true`.

## Task 8: DTO And API Compatibility

- [ ] **Step 1: Add nullable metadata fields**

Extend candidate report DTOs with:

```python
provider_mode: str | None = None
provider_status: str | None = None
fallback_used: bool | None = None
provider_audit_id: str | None = None
```

- [ ] **Step 2: Preserve existing clients**

Verify all existing candidate tests still pass without requiring these fields in request payloads.

- [ ] **Step 3: Run candidate API tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py -q
```

Expected: PASS.

## Task 9: Frontend Display

- [ ] **Step 1: Display metadata only when present**

Modify candidate report rendering in `backend/app/static/app.js` to show:

```text
Provider: fake_success_v1
Provider status: succeeded
Fallback used: no
```

Only render these rows when the returned JSON includes the fields.

- [ ] **Step 2: Keep existing actions unchanged**

Confirm `Mark reviewed`, `Reject draft`, and `Download Markdown` still render and behave the same.

- [ ] **Step 3: Run syntax check**

Run:

```powershell
node --check backend\app\static\app.js
```

Expected: no output and exit code `0`.

## Task 10: Fixture Hash And Final Verification

- [ ] **Step 1: Capture fixture hash before tests**

Run:

```powershell
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

- [ ] **Step 2: Run full verification**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
```

Expected:

```text
pytest passes
node --check passes
```

- [ ] **Step 3: Capture fixture hash after tests**

Run:

```powershell
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected: hash matches the value captured before tests.

## Task 11: Documentation

- [ ] **Step 1: Update API contract**

Document additive provider metadata fields and `candidate_provider_runs` as runtime SQLite audit data. State that no real provider adapter exists in this fake-provider implementation round.

- [ ] **Step 2: Update safety and handoff docs**

Update README, migration log, acceptance checklist, demo script, safety boundaries, and FAQ. Use this wording:

```text
Real live-provider adapters are outside MVP scope and belong to Phase 2.
```

- [ ] **Step 3: Record verification**

Record the final commands and fixture hash in closeout notes.

## Self-Review Checklist

- [ ] Plan uses fake providers only.
- [ ] Plan keeps real provider adapters outside MVP.
- [ ] Plan preserves deterministic local default behavior.
- [ ] Plan includes audit, validation, fallback, and fixture hash checks.
- [ ] Plan does not add LangGraph, OPC-UA/MQTT, MES/ERP/CMMS, work orders, permissions, equipment control, embeddings, vector databases, or live LLM calls.
