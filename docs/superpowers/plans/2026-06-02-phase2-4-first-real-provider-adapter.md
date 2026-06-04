# Phase 2.4 First Real Provider Adapter Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement one explicitly approved real provider adapter behind the existing provider boundary, default disabled, without checked-in secrets or equipment-control scope.

**Architecture:** Keep the existing candidate-report endpoint and `CandidateReportProvider` protocol. Add an approval record, a transport-injected real adapter, mocked-transport tests, failure taxonomy mapping, and sanitized audit metadata while preserving deterministic fallback and fake-provider behavior.

**Tech Stack:** FastAPI, Pydantic, SQLite, pytest, static JavaScript, environment configuration, and the Anthropic-compatible SDK path already proven in the PoC. Default tests still use mocked transports and make no real network model calls.

---

## Execution Gate

Do not execute implementation tasks until `docs/phase2_4_approval_record.md` exists and contains `approval_status: approved`.

The current safe default is:

```text
approval_status: unapproved
```

With `unapproved`, this plan may be reviewed and refined, but no real provider adapter code should be added.

## File Structure

- Create `docs/phase2_4_approval_record.md`: explicit approval values required before implementation.
- Create `backend/app/services/real_provider_transport.py`: small transport protocol plus an Anthropic-compatible transport.
- Modify `backend/app/services/candidate_provider.py`: add approval-gated real provider config parsing, missing-secret checks, real adapter shell, and failure normalization.
- Modify `backend/app/services/review_state_service.py`: route real provider failures through existing fallback/audit path without changing review state.
- Modify `backend/app/schemas/provider.py`: expose safe provider readiness fields only, no secrets.
- Modify `backend/app/services/review_state_service.py`: include real-provider readiness as unavailable unless approval and config are present.
- Modify `tests/test_mvp_api.py`: add mocked-transport tests for disabled mode, missing secret, timeout, invalid response, validation failure, fallback-disabled `503`, sanitized audit, and fake-provider regression.
- Modify docs after tests pass: `README.md`, `docs/api_contract.md`, `docs/safety_boundaries.md`, `docs/migration_log.md`, `docs/mvp_acceptance_checklist.md`.

## Non-Negotiable Constraints

- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work orders or permissions.
- No LangGraph.
- No LLM/Agent participation in deterministic anomaly detection.
- No LLM/Agent participation in final safety review.
- Provider output can only create `draft` candidate review-support material.
- No checked-in API keys, `.env` files, authorization headers, raw prompts, or raw provider responses.
- Default tests must not call a real external provider.

## Task 0: Approval Record

**Files:**
- Create: `docs/phase2_4_approval_record.md`

- [ ] **Step 1: Create the unapproved record**

```markdown
# Phase 2.4 Approval Record

approval_status: unapproved

provider_name: real_provider_v1
provider_vendor: deepseek_anthropic
model_name: deepseek-v4-pro[1m]
secret_source: environment_variable
api_key_env_var: INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY
compatible_api_key_env_var: DEEPSEEK_API_KEY
base_url: https://api.deepseek.com/anthropic
base_url_policy: approved_from_poc_config
timeout_seconds: 60
retry_enabled: false
max_attempts: 1
rate_limit_policy: operator_managed
prompt_response_retention: fingerprints_only
fallback_provider: deterministic_local_v1
manual_live_smoke_test: not_allowed_by_default

## Approval Checklist

- [ ] Provider vendor selected.
- [ ] Model name selected.
- [ ] Secret source confirmed outside the repository.
- [ ] Base URL policy confirmed.
- [ ] Timeout confirmed.
- [ ] Retry policy confirmed.
- [ ] Rate-limit expectation confirmed.
- [ ] Prompt/response retention decision confirmed.
- [ ] Redaction checklist accepted.
- [ ] Fallback policy confirmed.
- [ ] Mocked-transport tests accepted as default verification.
- [ ] Manual live smoke test policy confirmed.

## Boundary

No real provider adapter implementation may begin while `approval_status` is
`unapproved`.
```

- [ ] **Step 2: Stop if approval is missing**

Run:

```powershell
Select-String -Path docs\phase2_4_approval_record.md -Pattern "approval_status: approved"
```

Expected before implementation: no match. Stop the implementation here and ask for explicit approval values.

## Task 1: Real Provider Transport Boundary

**Files:**
- Create: `backend/app/services/real_provider_transport.py`
- Test: `tests/test_mvp_api.py`

- [ ] **Step 1: Write failing transport tests**

Add:

```python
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

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    assert response.json()["generator_name"] == "deterministic_local_v1"
    assert response.json()["provider_status"] == "disabled_fallback"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_real_provider_transport_is_not_used_when_live_disabled -q
```

Expected: FAIL because `real_provider_transport_factory` and `real_provider_v1` do not exist.

- [ ] **Step 3: Create transport protocol**

```python
from __future__ import annotations

from typing import Protocol


class RealProviderTransport(Protocol):
    def complete_json(self, payload: dict, timeout_seconds: int) -> dict:
        ...


class AnthropicMessagesTransport:
    def complete_json(self, payload: dict, timeout_seconds: int) -> dict:
        """Use the approved Anthropic-compatible SDK path; tests mock this."""
        ...
```

- [ ] **Step 4: Run test to verify it passes after candidate provider wiring**

Run the same test after Task 2 implementation.

Expected: PASS.

## Task 2: Approval-Gated Real Provider Adapter

**Files:**
- Modify: `backend/app/services/candidate_provider.py`
- Test: `tests/test_mvp_api.py`

- [ ] **Step 1: Write missing-secret fallback test**

```python
def test_real_provider_missing_secret_uses_deterministic_fallback(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.delenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", raising=False)
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK", "deterministic_local_v1")
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "deterministic_local_v1"
    assert body["provider_status"] == "failed_fallback"
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "missing_secret"
    assert rows[0]["fallback_reason"] == "missing provider API key"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_real_provider_missing_secret_uses_deterministic_fallback -q
```

Expected: FAIL because real provider handling is not implemented.

- [ ] **Step 3: Add config fields and real adapter shell**

Add to `candidate_provider.py`:

```python
@dataclass(frozen=True)
class RealProviderSettings:
    provider_vendor: str
    model_name: str
    base_url: str
    api_key: str | None
    max_tokens: int


def load_real_provider_settings() -> RealProviderSettings:
    return RealProviderSettings(
        provider_vendor=os.getenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_VENDOR", "deepseek_anthropic"),
        model_name=os.getenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL", "deepseek-v4-pro[1m]"),
        base_url=os.getenv(
            "INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL",
            "https://api.deepseek.com/anthropic",
        ),
        api_key=os.getenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY") or os.getenv("DEEPSEEK_API_KEY"),
        max_tokens=1600,
    )


def real_provider_transport_factory():
    from backend.app.services.real_provider_transport import AnthropicMessagesTransport

    settings = load_real_provider_settings()
    if not settings.api_key:
        raise ProviderUnavailableError("missing provider API key")
    if not settings.base_url:
        raise ProviderUnavailableError("missing provider base URL")
    if os.getenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "").strip().lower() != "true":
        raise ProviderUnavailableError("manual live smoke flag is not enabled")
    return AnthropicMessagesTransport(
        api_key=settings.api_key,
        base_url=settings.base_url,
        model_name=settings.model_name,
        max_tokens=settings.max_tokens,
    )
```

Add a `RealProviderAdapter` that converts `CandidateProviderRequest` into a minimal payload and maps returned JSON into `CandidateProviderResult`. Do not store raw payloads.

- [ ] **Step 4: Run missing-secret test**

Expected: PASS after service-layer fallback mapping in Task 3.

## Task 3: Failure Taxonomy Mapping

**Files:**
- Modify: `backend/app/services/candidate_provider.py`
- Modify: `backend/app/services/review_state_service.py`
- Test: `tests/test_mvp_api.py`

- [ ] **Step 1: Write timeout and invalid-response tests**

```python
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
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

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
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    rows = _provider_run_rows(db_path)
    assert rows[0]["error_code"] == "provider_invalid_response"
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_real_provider_timeout_maps_to_failed_fallback tests\test_mvp_api.py::test_real_provider_invalid_response_maps_to_failed_fallback -q
```

Expected: FAIL before taxonomy implementation.

- [ ] **Step 3: Implement taxonomy helper**

```python
def provider_error_code(exc: Exception) -> str:
    if isinstance(exc, TimeoutError):
        return "provider_timeout"
    message = str(exc).lower()
    if "api key" in message:
        return "missing_secret"
    if "base url" in message:
        return "misconfigured_provider"
    if "invalid response" in message:
        return "provider_invalid_response"
    if "validation" in message:
        return "provider_validation_failed"
    return "unknown_provider_error"
```

- [ ] **Step 4: Route exceptions through existing fallback**

In `review_state_service.py`, use `provider_error_code(exc)` instead of the current generic `provider_error` for `real_provider_v1`. Keep fake-provider tests unchanged.

- [ ] **Step 5: Run taxonomy tests**

Expected: PASS.

## Task 4: Mocked Success Path

**Files:**
- Modify: `backend/app/services/candidate_provider.py`
- Test: `tests/test_mvp_api.py`

- [ ] **Step 1: Write mocked success test**

```python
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
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]

    response = client.post(f"/api/events/{event_id}/candidate-report")

    assert response.status_code == 200
    body = response.json()
    assert body["generator_name"] == "real_provider_v1"
    assert body["provider_status"] == "succeeded"
    assert body["fallback_used"] is False
    rows = _provider_run_rows(db_path)
    assert rows[0]["provider_name"] == "real_provider_v1"
    assert rows[0]["response_fingerprint"]
    assert "test-key" not in str(rows[0])
```

- [ ] **Step 2: Run test to verify it fails**

Expected: FAIL until adapter success mapping exists.

- [ ] **Step 3: Implement success mapping**

Map transport JSON to `CandidateProviderResult` with required fields. Run through `validate_provider_result`.

- [ ] **Step 4: Run mocked success test**

Expected: PASS.

## Task 5: Provider Status Readiness

**Files:**
- Modify: `backend/app/services/review_state_service.py`
- Modify: `backend/app/schemas/provider.py`
- Test: `tests/test_mvp_api.py`

- [ ] **Step 1: Write readiness test**

```python
def test_provider_status_reports_real_adapter_unavailable_without_approval(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER", "real_provider_v1")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED", "true")
    monkeypatch.setenv("INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY", "test-key")
    client, _ = make_client(tmp_path, monkeypatch)

    response = client.get("/api/provider/status")

    assert response.status_code == 200
    body = response.json()
    assert body["configured_provider"] == "real_provider_v1"
    assert body["network_model_calls_enabled"] is False
    assert "api_key" not in body
```

- [ ] **Step 2: Run test to verify it fails**

Expected: FAIL if the status endpoint leaks unsafe readiness or missing fields.

- [ ] **Step 3: Keep status sanitized**

If adding new fields, only expose booleans and names. Do not expose key values, authorization headers, raw prompt text, or raw response text.

- [ ] **Step 4: Run readiness test**

Expected: PASS.

## Task 6: Documentation And Manual Smoke Policy

**Files:**
- Modify: `README.md`
- Modify: `docs/api_contract.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/mvp_acceptance_checklist.md`
- Create: `docs/phase2_4_manual_live_smoke_test.md`

- [ ] **Step 1: Document default verification**

Add this wording:

```text
Default tests use mocked transport and must not call an external provider.
Manual live smoke tests are not part of pytest and require explicit operator
approval, external secret configuration, and a disposable test prompt.
```

- [ ] **Step 2: Document manual smoke command shape without real secrets**

```powershell
$env:INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER="real_provider_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED="true"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK="deterministic_local_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL="<operator supplied>"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL="<operator supplied>"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY="<set outside repo>"
```

Do not include a real API key in docs.

- [ ] **Step 3: Update acceptance checklist**

Include:

```text
pytest uses mocked transport only.
No raw provider payloads are persisted.
No API key appears in docs, logs, SQLite, frontend responses, or tests.
Fixture feedback hash remains unchanged.
```

## Task 7: Final Verification

**Files:**
- None

- [ ] **Step 1: Capture fixture hash before tests**

Run:

```powershell
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

- [ ] **Step 2: Run full tests and syntax check**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
```

Expected:

```text
pytest passes
node --check exits 0
```

- [ ] **Step 3: Capture fixture hash after tests**

Run:

```powershell
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected: hash matches the pre-test value.

## Self-Review Checklist

- [ ] Plan starts with an approval gate.
- [ ] Plan does not require checked-in secrets.
- [ ] Plan keeps default tests mocked and offline.
- [ ] Plan preserves fake-provider regression tests.
- [ ] Plan keeps deterministic fallback visible.
- [ ] Plan avoids real CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work orders, permissions, LangGraph, automatic shutdown, and automatic parameter changes.
- [ ] Plan keeps provider output as draft review-support material only.
