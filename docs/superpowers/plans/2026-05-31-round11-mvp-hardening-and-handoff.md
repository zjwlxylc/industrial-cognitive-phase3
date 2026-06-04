# Round11 MVP Hardening And Handoff Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the MVP repeatable to demo, verify, reset, and hand off without adding new business workflow scope.

**Architecture:** Add a small standalone runtime reset utility under `scripts/` with pytest coverage. Add operator-facing docs for demo and acceptance. Update README and migration log to make the current handoff path obvious.

**Tech Stack:** Python standard library, pytest, FastAPI existing app, static frontend docs.

---

## File Structure

- Create: `scripts/__init__.py`
- Create: `scripts/reset_runtime_state.py`
  - Reset selected SQLite runtime DB plus `-wal` and `-shm` sidecar files.
- Modify: `tests/test_mvp_api.py`
  - Add tests for reset behavior and fixture non-write.
- Create: `docs/mvp_demo_script.md`
  - Human demo runbook.
- Create: `docs/mvp_acceptance_checklist.md`
  - Final verification checklist.
- Modify: `README.md`
  - Update current capabilities, reset, verification, and handoff docs.
- Modify: `docs/migration_log.md`
  - Append round11 completion notes.

## Tasks

### Task 1: Runtime Reset Utility

- [ ] Add failing tests that import `scripts.reset_runtime_state`.
- [ ] Verify tests fail with `ModuleNotFoundError`.
- [ ] Implement `reset_runtime_state(db_path, backup=False, backup_dir=None)`.
- [ ] Include SQLite sidecars: `db`, `db-wal`, `db-shm`.
- [ ] Add CLI options: `--db-path`, `--backup`, `--yes`.
- [ ] Re-run focused tests.

### Task 2: Handoff Docs

- [ ] Add `docs/mvp_demo_script.md` with step-by-step demo flow.
- [ ] Add `docs/mvp_acceptance_checklist.md` with command/API/browser/safety checks.
- [ ] Update README current state and reset/verification commands.
- [ ] Update migration log.

### Task 3: Verification

- [ ] Run `pytest -q`.
- [ ] Run `node --check backend\app\static\app.js`.
- [ ] Run reset utility against a temporary DB.
- [ ] Do a lightweight API/browser smoke check if a port is available.
