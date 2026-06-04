# Round10 Review Workflow Refinement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a small reopen-review workflow and expose existing case editing in the static frontend.

**Architecture:** Keep review state changes in the existing SQLite-backed `ReviewStateService` state machine. Reuse the existing `PATCH /api/cases/{case_id}` backend contract for case editing, adding only frontend controls and focused tests for the new reopen action.

**Tech Stack:** FastAPI, Pydantic, SQLite, static JavaScript/CSS, pytest, FastAPI TestClient.

---

## File Structure

- Modify: `tests/test_mvp_api.py`
  - Add failing tests for `reopen_review` transitions and timeline event.
- Modify: `backend/app/schemas/review_state.py`
  - Add `reopen_review` to `ReviewAction`.
- Modify: `backend/app/services/review_state_service.py`
  - Add allowed reopen transitions and action metadata.
- Modify: `backend/app/static/app.js`
  - Add frontend reopen action and case edit forms.
- Modify: `backend/app/static/styles.css`
  - Add compact case form styles.
- Modify: `docs/api_contract.md`
  - Document `reopen_review` and case editing UI expectations.
- Modify: `docs/migration_log.md`
  - Append round10 completion notes.

## Tasks

### Task 1: Reopen Review API

- [ ] Add tests proving `confirmed -> viewed`, `rejected -> viewed`, and `archived -> viewed` work through `POST /api/events/{event_id}/review-actions`.
- [ ] Verify tests fail because `reopen_review` is not accepted yet.
- [ ] Add `reopen_review` to the action literal.
- [ ] Add allowed transitions and action metadata in the review state service.
- [ ] Re-run tests and confirm the new tests pass.

### Task 2: Frontend Case Editing

- [ ] Add a `patchJson` helper in `app.js`.
- [ ] Replace read-only case-base cards with compact editable forms for human-owned fields.
- [ ] Add save handlers that call `PATCH /api/cases/{case_id}` and reload current data.
- [ ] Keep `Similar cases` read-only.
- [ ] Run `node --check backend\app\static\app.js`.

### Task 3: Documentation and Verification

- [ ] Update API contract for `reopen_review`.
- [ ] Update migration log with round10 scope and safety boundary.
- [ ] Run `pytest -q`.
- [ ] Run `node --check backend\app\static\app.js`.
- [ ] Verify with a temporary SQLite database and browser/API path.
