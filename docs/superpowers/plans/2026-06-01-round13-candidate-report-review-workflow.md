# Round13 Candidate Report Review Workflow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a small engineer-owned review workflow for round12 candidate reports.

**Architecture:** Keep candidate generation unchanged. Add a PATCH endpoint that updates an existing SQLite candidate report from `draft` to `reviewed` or `rejected`, records a timeline event, and exposes compact UI buttons in the Candidate tab.

**Tech Stack:** FastAPI, Pydantic, SQLite, static JavaScript, pytest, Node syntax check.

---

## File Structure

- Modify `tests/test_mvp_api.py`: add TDD coverage for candidate review, reject, illegal transition, 404, and fixture non-write behavior.
- Modify `backend/app/schemas/review_state.py`: add `CandidateReportUpdateDTO`.
- Modify `backend/app/adapters/sqlite_review_store.py`: add lookup and status update methods.
- Modify `backend/app/services/review_state_service.py`: validate candidate status transition and choose timeline event type.
- Modify `backend/app/api/routes_candidate_reports.py`: add `PATCH /api/candidate-reports/{candidate_report_id}`.
- Modify `backend/app/static/app.js`: add Review/Reject candidate buttons and reload selected event.
- Modify `backend/app/static/styles.css`: style `reviewed` / `rejected` candidate badges.
- Modify docs after tests pass: `docs/api_contract.md`, `docs/migration_log.md`, `README.md` if needed, and `../docs/project_faq.md`.

## Task 1: API Tests

- [ ] Add tests in `tests/test_mvp_api.py`:
  - create a candidate report, patch it to `reviewed`, assert status and `candidate_report_reviewed` timeline.
  - create a candidate report, patch it to `rejected`, assert status and `candidate_report_rejected` timeline.
  - patch an unknown candidate ID and assert `404`.
  - patch a candidate twice and assert second transition returns `400`.
  - verify fixture feedback hash remains unchanged.

- [ ] Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py -q
```

Expected before implementation: candidate review tests fail because PATCH route does not exist.

## Task 2: Backend Implementation

- [ ] Add `CandidateReportUpdateDTO`:

```python
class CandidateReportUpdateDTO(BaseModel):
    candidate_status: CandidateReportStatus
```

- [ ] Add SQLite methods:
  - `get_candidate_report(candidate_report_id)`
  - `update_candidate_report_status(candidate_report_id, candidate_status, timeline_event_type)`

- [ ] Add service method `update_candidate_report(candidate_report_id, payload)`:
  - missing candidate returns `None`.
  - only `draft -> reviewed` and `draft -> rejected` are legal.
  - target `draft` is rejected.
  - timeline event type is `candidate_report_reviewed` or `candidate_report_rejected`.

- [ ] Add PATCH route:

```text
PATCH /api/candidate-reports/{candidate_report_id}
```

Expected responses:
  - `200` updated candidate report.
  - `404` for unknown candidate.
  - `400` for illegal transition.

## Task 3: Frontend

- [ ] In `renderCandidateReports()`, show Review and Reject buttons only for `draft` candidates.
- [ ] Add `updateCandidateReportStatus(candidateReportId, candidateStatus)` using existing `patchJson`.
- [ ] Reload the selected event after status update.
- [ ] Add timeline label entries for `candidate_report_reviewed` and `candidate_report_rejected`.

## Task 4: Docs And Verification

- [ ] Update docs with the new PATCH API and candidate status transition rule.
- [ ] Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
```

- [ ] Verify API manually:

```text
POST  /api/events/{event_id}/candidate-report
PATCH /api/candidate-reports/{candidate_report_id}
GET   /api/events/{event_id}/timeline
```

- [ ] Verify fixture hash is unchanged.
