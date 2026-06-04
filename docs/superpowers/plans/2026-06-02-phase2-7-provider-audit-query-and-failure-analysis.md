# Phase 2.7 Provider Audit Query And Failure Analysis Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add provider audit filtering, recent-run limits, sanitized Markdown export, and frontend failure classification without exposing raw provider payloads or secrets.

**Architecture:** Extend the existing event-scoped provider audit endpoint and SQLite query path. Keep audit data sanitized and fingerprint-only. Add lightweight Candidate-tab filters and reason labels on top of the existing provider audit display.

**Tech Stack:** FastAPI, Pydantic DTOs, SQLite, vanilla JavaScript, pytest, Node syntax check.

---

### Task 1: Audit Query Filters

**Files:**
- Modify: `tests/test_mvp_api.py`
- Modify: `backend/app/api/routes_provider.py`
- Modify: `backend/app/services/review_state_service.py`
- Modify: `backend/app/adapters/sqlite_review_store.py`

- [x] **Step 1: Write failing API test**

Add a test that creates multiple provider audit rows for one event and verifies:

```text
GET /api/events/{event_id}/provider-runs?status=failed_fallback
GET /api/events/{event_id}/provider-runs?error_code=provider_error
GET /api/events/{event_id}/provider-runs?provider_name=fake_failure_v1
GET /api/events/{event_id}/provider-runs?limit=1
```

The response must remain sanitized and must not contain raw prompts, raw responses, API keys, Authorization headers, or secret values.

- [x] **Step 2: Verify RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_provider_runs_endpoint_filters_audit_rows -q
```

Expected RED:

```text
AssertionError
```

- [x] **Step 3: Implement minimal query support**

Add optional query params and dynamic SQLite predicates. Clamp `limit` to `1..100`.

### Task 2: Sanitized Markdown Export

**Files:**
- Modify: `tests/test_mvp_api.py`
- Modify: `backend/app/api/routes_provider.py`
- Modify: `backend/app/services/review_state_service.py`

- [x] **Step 1: Write failing export test**

Add a test for:

```text
GET /api/events/{event_id}/provider-runs/markdown?error_code=provider_error
```

Expected content:

```text
# Provider Audit
provider_run_id
provider_name
status
error_code
request_fingerprint
```

Forbidden content:

```text
raw_request
raw_response
api_key
Authorization
test-key
```

- [x] **Step 2: Verify RED**

Expected RED:

```text
404 Not Found
```

- [x] **Step 3: Implement export**

Return `text/markdown; charset=utf-8` and `Content-Disposition` attachment. Reuse the same filters as the JSON endpoint.

### Task 3: Frontend Failure Classification

**Files:**
- Modify: `tests/test_mvp_api.py`
- Modify: `backend/app/static/app.js`
- Modify: `backend/app/static/styles.css`

- [x] **Step 1: Write failing static frontend test**

Assert `app.js` contains:

```text
providerRunFilters
renderProviderRunFilters
providerFailureLabel
provider-runs/markdown
error_code
provider_name
```

- [x] **Step 2: Verify RED**

Run the targeted test and expect failure because these controls do not exist yet.

- [x] **Step 3: Implement minimal frontend**

Add status, error code, provider name, and limit filter controls in the Candidate tab. Show friendly failure labels and a sanitized Markdown export link.

### Task 4: Documentation And Verification

**Files:**
- Create: `docs/phase2_7_provider_audit_query_and_failure_analysis.md`
- Modify: `README.md`
- Modify: `docs/api_contract.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/mvp_acceptance_checklist.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/safety_boundaries.md`

- [x] **Step 1: Document Phase 2.7 scope**

State that Phase 2.7 improves audit visibility only and does not add provider production integration.

- [x] **Step 2: Run final acceptance**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg --case-sensitive -n "sk-[A-Za-z0-9]{12,}" .
rg --case-sensitive -n "Bearer\s+[A-Za-z0-9._-]{8,}" .
rg --case-sensitive -n "Authorization\s*:" .
```

Expected:

```text
pytest passes.
node --check passes.
fixture hash remains F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48.
sensitive scans return no matches.
```
