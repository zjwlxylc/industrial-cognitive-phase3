# Phase 3.9 Workspace Naming Cleanup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rename the historical Phase 2 workspace directory after Phase 3 closeout and before Phase 4 planning.

**Architecture:** Use one repository-level `git mv` from `industrial-cognitive-phase2` to `industrial-cognitive-system`, then update active documentation references. Keep historical migration entries intact when they describe prior directory names. No runtime/provider/API/frontend behavior changed.

**Tech Stack:** Git, Markdown, Python 3.11+, pytest, existing Phase 3 governance gate scripts.

---

## Scope

Phase 3.9 performs the actual workspace directory rename that Phase 3.8 planned.

It must not:
- add provider adapters or provider execution paths,
- add API behavior or frontend behavior,
- add retry/background provider calls,
- add work orders or complex permissions,
- add CNC/PLC/SCADA, OPC-UA/MQTT, or MES/ERP/CMMS integration,
- approve provider expansion or production-control behavior.

## File Structure

- Create `tests/test_phase3_workspace_naming_cleanup.py`: regression tests for the renamed workspace and Phase 3.9 references.
- Create `docs/phase3_9_workspace_naming_cleanup.md`: cleanup record.
- Modify `README.md`: replace the active workspace naming note and active run/verify paths.
- Modify `docs/phase2_roadmap.md`: add Phase 3.9 under Post-Phase-2 Planning.
- Modify `docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md`: mark the planned cleanup as executed by Phase 3.9.
- Modify `docs/provider_runbook.md`: add Phase 3.9 reference.
- Modify `docs/safety_boundaries.md`: add Phase 3.9 boundary.
- Modify `docs/migration_log.md`: append Phase 3.9 completion entry.
- Rename directory with `git mv industrial-cognitive-phase2 industrial-cognitive-system`.

### Task 1: Write Phase 3.9 Regression Test

**Files:**
- Create: `tests/test_phase3_workspace_naming_cleanup.py`

- [x] **Step 1: Write the failing test**

Assert the test runs from `industrial-cognitive-system`, the old directory no
longer exists, Phase 3.9 docs exist, and active docs reference the renamed
workspace.

- [x] **Step 2: Run RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_workspace_naming_cleanup.py -q
```

Expected result: fail because the workspace is still named
`industrial-cognitive-phase2` and Phase 3.9 documents are absent.

### Task 2: Rename Workspace And Update Active References

**Files:**
- Create: `docs/phase3_9_workspace_naming_cleanup.md`
- Modify: `README.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`

- [ ] **Step 1: Add cleanup record and references**

Create a cleanup record documenting:
- old name: `industrial-cognitive-phase2`,
- new name: `industrial-cognitive-system`,
- command: `git mv industrial-cognitive-phase2 industrial-cognitive-system`,
- no runtime/provider/API/frontend behavior changed,
- Phase 4 can start from the renamed workspace,
- persistent boundaries remain unchanged.

- [ ] **Step 2: Rename directory**

From the repository root:

```powershell
git mv industrial-cognitive-phase2 industrial-cognitive-system
```

- [ ] **Step 3: Run GREEN**

From `industrial-cognitive-system`:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_workspace_naming_cleanup.py -q
```

Expected result: pass.

### Task 3: Verify And Commit

**Files:**
- All renamed workspace files and Phase 3.9 documentation/test changes.

- [ ] **Step 1: Run final verification commands**

Run from `industrial-cognitive-system`:

```powershell
python -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
python scripts/phase3_governance_gate_check.py
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
python scripts/phase3_release_evidence_snapshot.py
```

- [ ] **Step 2: Commit and push**

Run from the repository root:

```powershell
git add -A
git commit -m "docs: rename workspace for phase 3.9"
git push origin main
```
