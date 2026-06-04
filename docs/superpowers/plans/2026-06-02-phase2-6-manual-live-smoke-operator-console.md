# Phase 2.6 Manual Live Smoke Operator Console Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Surface Phase 2.5 readiness and the explicit manual smoke path in the local operator UI.

**Architecture:** Reuse the existing Candidate tab and provider status API. Add only frontend rendering and an explicit button wired to the existing smoke endpoint, keeping the normal candidate endpoint separated from live transport.

**Tech Stack:** FastAPI, SQLite, vanilla JavaScript, CSS, pytest, Node syntax check.

---

### Task 1: Frontend Contract Test

**Files:**
- Modify: `tests/test_mvp_api.py`
- Read: `backend/app/static/app.js`

- [x] **Step 1: Write the failing test**

Add `test_phase2_6_frontend_exposes_manual_smoke_operator_controls` to assert that `app.js` contains the explicit smoke endpoint, `runManualProviderSmoke`, `manualSmokeButton`, readiness fields, and safety confirmation text.

- [x] **Step 2: Verify RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_phase2_6_frontend_exposes_manual_smoke_operator_controls -q
```

Expected RED:

```text
AssertionError: assert '/provider-smoke-test' in app_js
```

### Task 2: Candidate Tab Operator Controls

**Files:**
- Modify: `backend/app/static/app.js`
- Modify: `backend/app/static/styles.css`

- [x] **Step 1: Implement minimal JS**

Add:

```text
runManualProviderSmoke()
manualSmokeButton
readiness pills for Phase 2.5 fields
readiness blocker display
operator confirmation text
```

The button is enabled only when `state.providerStatus?.network_call_allowed` is true.

- [x] **Step 2: Implement minimal CSS**

Add styles for disabled buttons and readiness pills.

- [x] **Step 3: Verify GREEN**

Run the same targeted pytest command and expect:

```text
1 passed
```

### Task 3: Documentation And Acceptance

**Files:**
- Create: `docs/phase2_6_manual_live_smoke_operator_console.md`
- Modify: `README.md`
- Modify: `docs/api_contract.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/mvp_acceptance_checklist.md`
- Modify: `docs/phase2_roadmap.md`

- [x] **Step 1: Document scope and safety boundary**

State that Phase 2.6 is an operator UI for manual smoke readiness and does not expand production or equipment-control scope.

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
