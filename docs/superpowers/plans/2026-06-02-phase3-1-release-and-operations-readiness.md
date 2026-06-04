# Phase 3.1 Release And Operations Readiness Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Start Phase 3.1 with documentation-only release and operations readiness governance.

**Architecture:** Keep Phase 3.1 as a docs-and-verification boundary. Add one readiness record, wire it into existing handoff docs, and add a docs regression test that proves the phase remains planning-only.

**Tech Stack:** Markdown documentation, pytest docs regression coverage, existing Phase 2 Python test suite.

---

## Subitem Sequence

1. Phase 3.1.1 Release Readiness Checklist.
2. Phase 3.1.2 Operations Runbook Closeout.
3. Phase 3.1.3 Release Candidate Evidence Package.

### Task 1: Add Phase 3.1 Readiness Record

**Files:**
- Create: `docs/phase3_1_release_and_operations_readiness.md`

- [x] **Step 1: Create the readiness record**

Add a document that names `v0.2.0-phase2-complete` as the release baseline,
records the no-new-capability startup assumptions, defines release operations
workstreams, and lists acceptance criteria.

- [x] **Step 2: Verify the document contains the persistent boundary**

Run:

```powershell
rg -n "Phase 3.1|v0.2.0-phase2-complete|Default tests must not call a real provider|Do not connect real CNC/PLC/SCADA" docs\phase3_1_release_and_operations_readiness.md
```

Expected: all four phrases are found.

### Task 2: Wire Phase 3.1 Into Handoff Docs

**Files:**
- Modify: `README.md`
- Modify: `docs/phase2_10_final_handoff_and_delivery_package.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/phase3_entry_questions.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`

- [x] **Step 1: Add cross-references**

Add concise Phase 3.1 references that point to
`docs/phase3_1_release_and_operations_readiness.md` and state that Phase 3.1 is
release/operations readiness planning only.

- [x] **Step 2: Preserve safety wording**

Ensure updated docs include:

```text
No real CNC/PLC/SCADA integration
No automatic shutdown
No automatic machining-parameter changes
No OPC-UA/MQTT
No MES/ERP/CMMS
No LangGraph
Default tests must not call a real provider
```

### Task 3: Add Docs Regression Coverage

**Files:**
- Modify: `tests/test_mvp_api.py`

- [x] **Step 1: Add a focused docs test**

Add `test_phase3_1_release_and_operations_readiness_is_planning_only` to assert
the new record exists and includes the release baseline, planning-only boundary,
default no-real-provider test posture, and no industrial integration boundary.

- [x] **Step 2: Run the focused docs test**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_phase3_1_release_and_operations_readiness_is_planning_only -q
```

Expected: one test passes.

### Task 4: Verify Phase 3.1 Closeout

**Files:**
- No additional edits.

- [x] **Step 1: Run full pytest**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
```

Expected: all tests pass.

- [x] **Step 2: Run JavaScript syntax check**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
```

Expected: no syntax output and exit code 0.

- [x] **Step 3: Run sensitive-information scan**

Run:

```powershell
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
```

Expected: no checked-in API key, Bearer token, or real Authorization header.

### Task 5: Complete Phase 3.1 Subitem Records

**Files:**
- Create: `docs/phase3_1_1_release_readiness_checklist.md`
- Create: `docs/phase3_1_2_operations_runbook_closeout.md`
- Create: `docs/phase3_1_3_release_candidate_evidence_package.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/phase3_1_release_and_operations_readiness.md`
- Modify: `tests/test_mvp_api.py`

- [x] **Step 1: Write docs regression tests first**

Add focused tests for the release checklist, operations closeout, and evidence
package.

- [x] **Step 2: Run tests and verify red**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_phase3_1_1_release_readiness_checklist_is_executable tests\test_mvp_api.py::test_phase3_1_2_operations_runbook_closeout_preserves_provider_boundary tests\test_mvp_api.py::test_phase3_1_3_release_candidate_evidence_package_records_gate -q
```

Expected: three failures because the subitem docs do not exist yet.

- [x] **Step 3: Create Phase 3.1.1 release readiness checklist**

Document release baseline, default provider state, verification commands,
sensitive-information scan, fixture hash, rollback, and hard safety boundaries.

- [x] **Step 4: Create Phase 3.1.2 operations runbook closeout**

Document default startup, pre-demo checks, manual smoke prerequisites, failure
interpretation, rollback conditions, and persistent boundaries.

- [x] **Step 5: Create Phase 3.1.3 evidence package**

Document verification results, risk list, deferred decisions, next-stage entry
criteria, and the rule that Phase 3.1 approves no new provider execution path.
