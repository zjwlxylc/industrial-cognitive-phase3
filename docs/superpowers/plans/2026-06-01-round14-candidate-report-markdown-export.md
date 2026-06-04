# Round14 Candidate Report Markdown Export Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a read-only Markdown download for existing candidate reports.

**Architecture:** Keep candidate generation and review status unchanged. Add a candidate-report ID-based export endpoint that formats the persisted SQLite candidate report into Markdown at response time, then add a compact frontend download link.

**Tech Stack:** FastAPI, SQLite, static JavaScript, pytest, Node syntax check.

---

## File Structure

- Modify `tests/test_mvp_api.py`: add TDD coverage for Markdown export, unknown candidate `404`, response headers, and fixture non-write behavior.
- Modify `backend/app/services/review_state_service.py`: add a read-only candidate report lookup method.
- Modify `backend/app/api/routes_candidate_reports.py`: add `GET /api/candidate-reports/{candidate_report_id}/markdown`.
- Modify `backend/app/static/app.js`: add a Markdown download link to each candidate report card.
- Modify docs after tests pass: `docs/api_contract.md`, `docs/migration_log.md`, `docs/mvp_acceptance_checklist.md`, `docs/mvp_demo_script.md`, `README.md`, and `../docs/project_faq.md`.

## Task 1: API Tests

- [x] Add tests in `tests/test_mvp_api.py`:
  - generate a candidate report and export it as Markdown.
  - assert `text/markdown` response type and attachment filename.
  - assert exported Markdown includes metadata, summary, and safety notes.
  - assert unknown candidate IDs return `404`.
  - assert fixture feedback content is unchanged.

- [x] Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_candidate_report_can_be_exported_as_markdown_without_writing_fixture tests\test_mvp_api.py::test_candidate_report_markdown_export_unknown_candidate_returns_404 -q
```

Expected before implementation: export test fails with `404` because the route does not exist.

## Task 2: Backend Implementation

- [x] Add `ReviewStateService.get_candidate_report(candidate_report_id)`.
- [x] Add `GET /api/candidate-reports/{candidate_report_id}/markdown`.
- [x] Format Markdown sections:
  - title,
  - candidate metadata,
  - summary,
  - evidence references,
  - missing information,
  - safety notes.
- [x] Return `404` for unknown candidate reports.
- [x] Do not write to SQLite, fixtures, timeline, or external systems.

## Task 3: Frontend

- [x] Add `Download Markdown` link for each candidate report.
- [x] Reuse existing `download-link` styling.

## Task 4: Docs And Verification

- [x] Update docs with the new export endpoint and round14 handoff notes.
- [x] Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
```

- [x] Verify fixture feedback hash is unchanged.
