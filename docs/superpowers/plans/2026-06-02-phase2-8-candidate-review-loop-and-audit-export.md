# Phase 2.8 Candidate Review Loop And Audit Export Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add engineer-owned candidate draft quality review fields and sanitized export audit records without letting provider output affect deterministic review state, case state, fixtures, or final safety review.

**Architecture:** Extend the existing `candidate_reports` runtime SQLite row with nullable human review fields, and add a small `candidate_export_records` runtime audit table for Markdown downloads. Keep the existing candidate PATCH endpoint and Markdown endpoint as the only API surface touched. The frontend adds compact controls inside the Candidate tab and displays export records as read-only audit summaries.

**Tech Stack:** FastAPI, Pydantic, SQLite, pytest, static JavaScript/CSS.

---

## Assumptions

- Phase 2.8 is additive to the existing Phase 2.5, 2.6, and 2.7 uncommitted work.
- Candidate quality review fields are human-owned metadata on the candidate draft, not deterministic event review state.
- Markdown export audit records store only candidate/export metadata and sanitized notes; they do not store raw provider prompts, raw provider responses, API keys, Authorization headers, or secrets.
- Default tests must not trigger real provider calls.

## Success Criteria

- A draft candidate can be marked `reviewed` or `rejected` with quality fields: usefulness, evidence alignment, missing or wrong points, and engineer notes.
- Illegal candidate status transitions remain rejected.
- Candidate Markdown export records a sanitized runtime audit row and the candidate detail/list response exposes export summaries.
- Frontend Candidate tab includes controls for quality review fields and displays export audit summaries.
- Documentation covers the API contract, safety boundary, roadmap, migration log, and Phase 2.8 completion record.
- Verification runs: `pytest -q`, `node --check backend\app\static\app.js`, fixture hash comparison, and sensitive information scan.

## File Responsibilities

- `backend/app/schemas/review_state.py`: Add DTO fields for candidate quality review metadata and export record summaries.
- `backend/app/adapters/sqlite_review_store.py`: Add nullable candidate review columns, export audit table, persistence helpers, and DTO mapping.
- `backend/app/services/review_state_service.py`: Preserve transition rules while passing review metadata to the store and recording candidate Markdown export.
- `backend/app/api/routes_candidate_reports.py`: Record export audit when Markdown is downloaded.
- `backend/app/static/app.js`: Add candidate review form controls and export audit display.
- `backend/app/static/styles.css`: Add small layout styles for the new controls.
- `tests/test_mvp_api.py`: Add failing tests first for review metadata, export audit, sanitization, and frontend controls.
- `docs/*.md`: Document Phase 2.8 scope and update existing project references.

## Task 1: Candidate Quality Review Tests

**Files:**
- Modify: `tests/test_mvp_api.py`

- [ ] **Step 1: Write failing API test for reviewed metadata**

Add a test that creates a candidate report, patches it to `reviewed`, and asserts the response includes:

```python
quality_usefulness="useful"
evidence_alignment="aligned"
missing_or_wrong_points="No missing evidence found."
engineer_notes="Ready for handoff review."
reviewed_at is not None
```

Also assert the event review state remains unchanged and the latest timeline event remains `candidate_report_reviewed`.

- [ ] **Step 2: Write failing API test for rejected metadata**

Add a test that patches a draft candidate to `rejected` with:

```python
quality_usefulness="not_useful"
evidence_alignment="misaligned"
missing_or_wrong_points="Evidence ref did not support the cause."
engineer_notes="Reject this draft."
```

Assert the response includes those fields, does not write fixture feedback, and keeps the candidate transition to `rejected`.

- [ ] **Step 3: Run targeted tests and verify RED**

Run:

```powershell
pytest tests\test_mvp_api.py::test_candidate_report_review_metadata_is_recorded_without_changing_event_review_state -q
pytest tests\test_mvp_api.py::test_candidate_report_rejection_metadata_is_recorded_without_writing_fixture -q
```

Expected: both fail because the DTO and persistence fields do not exist yet.

## Task 2: Candidate Quality Review Implementation

**Files:**
- Modify: `backend/app/schemas/review_state.py`
- Modify: `backend/app/adapters/sqlite_review_store.py`
- Modify: `backend/app/services/review_state_service.py`

- [ ] **Step 1: Extend DTOs minimally**

Add nullable response fields to `CandidateReportDTO` and optional request fields to `CandidateReportUpdateDTO`:

```python
quality_usefulness: str | None = None
evidence_alignment: str | None = None
missing_or_wrong_points: str = ""
engineer_notes: str = ""
reviewed_at: datetime | None = None
```

- [ ] **Step 2: Extend SQLite schema**

Add `_ensure_column` calls for:

```text
quality_usefulness TEXT
evidence_alignment TEXT
missing_or_wrong_points TEXT
engineer_notes TEXT
reviewed_at TEXT
```

- [ ] **Step 3: Persist fields on legal transition only**

Update `update_candidate_report_status` to accept the four metadata fields and set `reviewed_at` only when status changes from `draft` to `reviewed` or `rejected`.

- [ ] **Step 4: Run targeted tests and verify GREEN**

Run the two Task 1 tests and confirm they pass.

## Task 3: Candidate Markdown Export Audit Tests

**Files:**
- Modify: `tests/test_mvp_api.py`

- [ ] **Step 1: Write failing export audit test**

Create and review a candidate, download its Markdown, then fetch the candidate list. Assert the report contains one export record with:

```python
export_format == "markdown"
export_scope == "candidate_report"
sanitized is True
exported_at is not None
```

Assert Markdown includes quality review metadata but not raw provider prompts, raw responses, API keys, Authorization headers, or test secrets.

- [ ] **Step 2: Run targeted test and verify RED**

Run:

```powershell
pytest tests\test_mvp_api.py::test_candidate_report_markdown_export_records_sanitized_audit_summary -q
```

Expected: fails because export audit records do not exist yet.

## Task 4: Candidate Markdown Export Audit Implementation

**Files:**
- Modify: `backend/app/schemas/review_state.py`
- Modify: `backend/app/adapters/sqlite_review_store.py`
- Modify: `backend/app/services/review_state_service.py`
- Modify: `backend/app/api/routes_candidate_reports.py`

- [ ] **Step 1: Add export record DTO**

Add a small DTO:

```python
class CandidateExportRecordDTO(BaseModel):
    export_id: str
    candidate_report_id: str
    event_id: str
    export_format: str
    export_scope: str
    sanitized: bool
    exported_at: datetime
```

Expose `export_records: list[CandidateExportRecordDTO] = []` on `CandidateReportDTO`.

- [ ] **Step 2: Add SQLite export table**

Create `candidate_export_records` with:

```text
export_id TEXT PRIMARY KEY
candidate_report_id TEXT NOT NULL
event_id TEXT NOT NULL
export_format TEXT NOT NULL
export_scope TEXT NOT NULL
sanitized INTEGER NOT NULL
exported_at TEXT NOT NULL
```

- [ ] **Step 3: Record export in the Markdown route**

After a candidate report is found, call a service method to insert a sanitized Markdown export record before returning the response.

- [ ] **Step 4: Include quality metadata in Markdown**

Add a `## Engineer Candidate Review` section to candidate Markdown using only sanitized review fields.

- [ ] **Step 5: Run targeted test and verify GREEN**

Run the Task 3 test and confirm it passes.

## Task 5: Frontend Controls And Display Tests

**Files:**
- Modify: `tests/test_mvp_api.py`
- Modify: `backend/app/static/app.js`
- Modify: `backend/app/static/styles.css`

- [ ] **Step 1: Write failing frontend presence test**

Assert `app.js` contains these strings:

```text
candidateQualityReview
quality_usefulness
evidence_alignment
missing_or_wrong_points
engineer_notes
export_records
Download Markdown
```

- [ ] **Step 2: Run frontend presence test and verify RED**

Run:

```powershell
pytest tests\test_mvp_api.py::test_phase2_8_frontend_exposes_candidate_quality_review_and_export_audit -q
```

Expected: fails because the new controls are absent.

- [ ] **Step 3: Implement compact Candidate tab controls**

For draft candidates, render select/textarea controls for quality review metadata next to the existing reviewed/rejected actions. Send these fields in the existing PATCH request. For all candidates, render export record summaries if present.

- [ ] **Step 4: Run frontend presence test and node check**

Run:

```powershell
pytest tests\test_mvp_api.py::test_phase2_8_frontend_exposes_candidate_quality_review_and_export_audit -q
node --check backend\app\static\app.js
```

Expected: both pass.

## Task 6: Documentation And Full Verification

**Files:**
- Create: `docs/phase2_8_candidate_review_loop_and_audit_export.md`
- Modify: `README.md`
- Modify: `docs/api_contract.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/mvp_acceptance_checklist.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/safety_boundaries.md`

- [ ] **Step 1: Add Phase 2.8 completion record**

Document the new quality review fields, export audit table, safety boundary, and verification commands.

- [ ] **Step 2: Update existing docs surgically**

Add Phase 2.8 references without rewriting earlier phases.

- [ ] **Step 3: Run final verification**

Run:

```powershell
pytest -q
node --check backend\app\static\app.js
Get-FileHash fixtures\current_snapshot\feedback\interactive_feedback_records.json -Algorithm SHA256
rg -n "sk-[A-Za-z0-9]|Bearer\s+[A-Za-z0-9._-]+|Authorization\s*:" .
```

Expected:
- all tests pass,
- JavaScript syntax check exits 0,
- fixture hash remains unchanged from the Phase 2.7 baseline,
- sensitive scan finds no checked-in secrets or real Authorization headers.

## Self-Review Checklist

- [ ] Scope is additive and limited to candidate quality review and export audit.
- [ ] No default test calls a real provider.
- [ ] No raw prompt, raw response, API key, Authorization header, or secret persistence is introduced.
- [ ] Candidate quality review does not modify deterministic anomaly detection, event review state, case status, or final safety review.
- [ ] Existing candidate status transition rules remain intact.
