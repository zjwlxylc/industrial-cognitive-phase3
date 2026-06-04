# Phase 3.5 Release Evidence Snapshot Automation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a local release evidence snapshot generator that records Phase 3.4 governance evidence, fixture hash, Git state, and verification command references without expanding provider, API, frontend, retry, or industrial-system scope.

**Architecture:** Keep the snapshot generator as a standalone script under `scripts/`, importing the existing governance gate checker and returning JSON-ready dictionaries. Tests drive the public helper functions and CLI behavior before implementation.

**Tech Stack:** Python 3.11+, pytest, existing Phase 3 governance checker, Markdown/JSON documentation.

---

### Task 1: Snapshot Tests

**Files:**
- Create: `tests/test_phase3_release_evidence_snapshot.py`
- Create: `tests/fixtures/phase3_release_evidence/expected_minimal_snapshot_keys.json`
- Create: `tests/fixtures/phase3_release_evidence/dirty_status_example.json`

- [ ] **Step 1: Write the failing tests**

Write tests that import `build_release_evidence_snapshot`, assert required top-level keys, assert `default_tests_call_real_provider is False`, assert no raw prompt/response/API key/Authorization fields appear in serialized output, assert dirty injected Git status produces `status_clean is False`, and assert CLI stdout/output-file modes produce JSON.

- [ ] **Step 2: Run RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_release_evidence_snapshot.py -q
```

Expected: FAIL because `scripts.phase3_release_evidence_snapshot` does not exist yet.

### Task 2: Snapshot Generator

**Files:**
- Create: `scripts/phase3_release_evidence_snapshot.py`

- [ ] **Step 1: Implement the minimal script**

Implement:
- `SNAPSHOT_REQUIRED_KEYS`
- `VERIFICATION_COMMANDS`
- `SENSITIVE_SCAN_COMMAND`
- `compute_sha256(path)`
- `collect_git_status(repo_root)`
- `build_release_evidence_snapshot(repo_root, git_status_lines=None, git_head=None, generated_at=None)`
- CLI `main(argv=None)` with optional `--output`

The helper must call `run_governance_gate(repo_root, scan_paths=[repo_root / "docs"])`, record fixture hash for `fixtures/current_snapshot/feedback/interactive_feedback_records.json`, record Git HEAD/status, and never run pytest, node, rg, network calls, providers, or runtime DB writes.

- [ ] **Step 2: Run GREEN**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_release_evidence_snapshot.py -q
```

Expected: PASS.

### Task 3: Snapshot Schema And Handoff Docs

**Files:**
- Create: `docs/phase3_5_1_release_evidence_snapshot_schema.md`
- Create: `docs/templates/phase3_release_evidence_snapshot_template.json`
- Create: `docs/phase3_5_release_evidence_snapshot_automation.md`
- Modify: `README.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/phase3_1_1_release_readiness_checklist.md`
- Modify: `docs/phase3_4_governance_evidence_and_drift_detection.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`

- [ ] **Step 1: Document schema and commands**

Document required fields, the generator command, what the snapshot can prove, and what it cannot prove. Keep the wording explicit that the snapshot is evidence only and not an approval record or production safety system.

- [ ] **Step 2: Run documentation-sensitive checks**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\phase3_governance_gate_check.py
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\phase3_governance_gate_check.py --scan-docs docs --format json
```

Expected: PASS and JSON `passed: true`.

### Task 4: Final Verification And Version Control

**Files:**
- No new implementation files.

- [ ] **Step 1: Run final verification**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\phase3_governance_gate_check.py
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\phase3_governance_gate_check.py --scan-docs docs --format json
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\phase3_release_evidence_snapshot.py
```

Expected: tests pass, JavaScript syntax passes, fixture hash matches, sensitive scan has no real secret findings, governance checks pass, and snapshot JSON prints.

- [ ] **Step 2: Commit and push**

Run:

```powershell
git add .
git commit -m "docs: add phase 3.5 release evidence snapshot automation"
git push origin main
```
