# Phase 2.5 Manual Live Smoke Readiness Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add manual live smoke readiness and a single-event operator-controlled smoke path without making default provider requests.

**Architecture:** Reuse the existing candidate provider boundary, SQLite audit table, and candidate report persistence. Keep normal candidate generation deterministic unless live provider mode is explicitly routed through the manual smoke endpoint.

**Tech Stack:** FastAPI, Pydantic, SQLite, pytest, existing static frontend checks.

---

### Task 1: Baseline

**Files:**
- Read: `backend/app/services/candidate_provider.py`
- Read: `backend/app/services/review_state_service.py`
- Read: `backend/app/api/routes_provider.py`
- Read: `tests/test_mvp_api.py`

- [x] **Step 1: Verify baseline tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
```

Expected at start:

```text
45 passed, 1 warning
```

- [x] **Step 2: Record fixture hash**

Run:

```powershell
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected:

```text
F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48
```

### Task 2: Provider Readiness DTO

**Files:**
- Modify: `backend/app/schemas/provider.py`
- Modify: `backend/app/services/review_state_service.py`
- Test: `tests/test_mvp_api.py`

- [x] **Step 1: Write failing tests**

Add tests that assert `GET /api/provider/status` returns:

```text
adapter_available
live_mode_enabled
secret_present
base_url_present
model_present
manual_smoke_flag_enabled
network_call_allowed
readiness_blockers
```

The tests must assert the API key value is absent from the response.

- [x] **Step 2: Run targeted tests and confirm RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py -q -k "phase2_5"
```

Expected RED:

```text
KeyError: 'adapter_available'
```

- [x] **Step 3: Implement minimal DTO and service fields**

Add the fields to `ProviderStatusDTO` and compute them from existing config and sanitized env presence checks. Do not return secret values.

### Task 3: Explicit Manual Smoke Endpoint

**Files:**
- Modify: `backend/app/api/routes_provider.py`
- Modify: `backend/app/services/review_state_service.py`
- Test: `tests/test_mvp_api.py`

- [x] **Step 1: Write failing endpoint tests**

Add tests for:

```text
POST /api/events/{event_id}/provider-smoke-test
```

Cover manual flag disabled fallback, mocked success draft creation, unknown event `404`, and proof that the normal candidate-report endpoint does not call live transport.

- [x] **Step 2: Run targeted tests and confirm RED**

Expected RED:

```text
404 Not Found
```

- [x] **Step 3: Implement minimal endpoint and service gate**

Route the smoke endpoint to `create_candidate_report(..., manual_live_smoke_requested=True)`. Keep normal `POST /candidate-report` at `manual_live_smoke_requested=False`, which records `manual_live_smoke_disabled` instead of calling live transport.

### Task 4: Documentation And Verification

**Files:**
- Modify: `README.md`
- Modify: `docs/api_contract.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/mvp_acceptance_checklist.md`
- Modify: `docs/phase2_roadmap.md`
- Create: `docs/phase2_5_manual_live_smoke_readiness.md`

- [x] **Step 1: Document Phase 2.5 scope**

State that Phase 2.5 is not production integration and does not expand the external system boundary.

- [x] **Step 2: Run final acceptance**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected:

```text
pytest passes.
node --check passes.
fixture hash remains F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48.
```
