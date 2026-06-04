# Phase 2.9 Manual Smoke Governance And Regression Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Harden provider runtime governance by limiting explicit manual smoke attempts, making audit source visible, and documenting the provider regression matrix.

**Architecture:** Add a nullable `trigger_source` to `candidate_provider_runs` so audit rows can distinguish normal candidate generation from explicit manual smoke. Enforce a one-attempt-per-event manual smoke limit in the service before provider execution. Keep retries absent and keep all default tests on mocked or deterministic paths.

**Tech Stack:** FastAPI, Pydantic, SQLite, pytest, static JavaScript/CSS.

---

## Assumptions

- Phase 2.9 is additive to Phase 2.5 through Phase 2.8.
- Manual smoke governance applies to `POST /api/events/{event_id}/provider-smoke-test`.
- Default limit is one explicit manual smoke attempt per event in the runtime SQLite database.
- Any manual smoke attempt counts toward the limit, whether it succeeds or falls back.
- Normal `POST /api/events/{event_id}/candidate-report` provider fallback rows do not count toward the manual smoke limit.
- No retries are added unless explicitly approved later.

## Success Criteria

- A second manual smoke request for the same event returns `429` before calling the provider transport.
- Provider audit rows expose `trigger_source` as `candidate_report` or `manual_smoke`.
- Normal candidate fallback audit rows do not consume the manual smoke limit.
- Provider audit Markdown includes `trigger_source` and remains sanitized.
- Candidate tab shows the trigger source in provider audit rows.
- Docs include a Phase 2.9 regression matrix for readiness, manual smoke, audit query, and fallback behavior.

## Task 1: RED Tests

**Files:**
- Modify: `tests/test_mvp_api.py`

- [ ] **Step 1: Add manual smoke limit test**

Add `test_manual_provider_smoke_endpoint_limits_one_attempt_per_event_before_transport`.
Use a mocked real-provider transport with a call counter. First smoke succeeds.
Second smoke for the same event returns `429`, does not increment the call
counter, and leaves only one manual-smoke provider audit row.

- [ ] **Step 2: Add normal candidate fallback does not count test**

Add `test_normal_candidate_fallback_does_not_consume_manual_smoke_limit`.
Call the normal candidate endpoint with `real_provider_v1` configured and
deterministic fallback enabled. Then call the manual smoke endpoint with a
mocked success transport. Assert both audit rows exist and their
`trigger_source` values are `candidate_report` and `manual_smoke`.

- [ ] **Step 3: Add frontend presence test**

Add `test_phase2_9_frontend_exposes_provider_trigger_source`.
Assert `app.js` contains `trigger_source` and `Manual smoke limit`.

- [ ] **Step 4: Verify RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_manual_provider_smoke_endpoint_limits_one_attempt_per_event_before_transport tests\test_mvp_api.py::test_normal_candidate_fallback_does_not_consume_manual_smoke_limit tests\test_mvp_api.py::test_phase2_9_frontend_exposes_provider_trigger_source -q
```

Expected: failures because `trigger_source` and manual smoke limit do not exist yet.

## Task 2: Minimal Implementation

**Files:**
- Modify: `backend/app/schemas/provider.py`
- Modify: `backend/app/adapters/sqlite_review_store.py`
- Modify: `backend/app/services/review_state_service.py`
- Modify: `backend/app/api/routes_provider.py`
- Modify: `backend/app/static/app.js`

- [ ] **Step 1: Add `trigger_source` DTO and SQLite column**

Add `trigger_source: str = "candidate_report"` to `CandidateProviderRunDTO`.
Add `trigger_source TEXT` to `candidate_provider_runs` with migration support.

- [ ] **Step 2: Thread trigger source through audit creation**

Pass `trigger_source="manual_smoke"` when `manual_live_smoke_requested=True`,
otherwise pass `trigger_source="candidate_report"`.

- [ ] **Step 3: Enforce one manual smoke per event**

Before `create_candidate_report(..., manual_live_smoke_requested=True)`, count
manual smoke provider runs for the event. If at least one exists, raise a
service exception mapped to HTTP `429`.

- [ ] **Step 4: Render trigger source in frontend audit rows**

Show `Source manual_smoke` or `Source candidate_report` in provider audit
metadata. Add short copy mentioning the manual smoke limit.

- [ ] **Step 5: Verify GREEN**

Run the three targeted tests and `node --check backend\app\static\app.js`.

## Task 3: Documentation And Full Verification

**Files:**
- Create: `docs/phase2_9_manual_smoke_governance_and_regression.md`
- Modify: `README.md`
- Modify: `docs/api_contract.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/mvp_acceptance_checklist.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/safety_boundaries.md`

- [ ] **Step 1: Add regression matrix**

Document readiness, explicit smoke, repeated smoke limit, normal candidate
fallback, provider audit filters, Markdown audit export, and no-retry policy.

- [ ] **Step 2: Update existing docs surgically**

Add Phase 2.9 references and `trigger_source` contract details.

- [ ] **Step 3: Final verification**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
```

Expected:
- all tests pass,
- JavaScript syntax check exits 0,
- fixture hash remains unchanged,
- sensitive scan finds no checked-in secrets or real Authorization headers.

## Self-Review Checklist

- [ ] No default test calls a real provider.
- [ ] Repeated manual smoke is blocked before provider transport.
- [ ] Normal candidate fallback remains available and auditable.
- [ ] Provider audit remains sanitized metadata/fingerprint only.
- [ ] No retries are introduced.
- [ ] No industrial equipment-control scope is introduced.
