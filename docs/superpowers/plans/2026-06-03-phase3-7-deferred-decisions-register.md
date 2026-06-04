# Phase 3.7 Deferred Decisions Register Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a Phase 3.7 deferred decisions register from Phase 3 entry questions and the Phase 3.2 resolution matrix without adding runtime behavior.

**Architecture:** Keep Phase 3.7 documentation-only. Add one Markdown register, one documentation regression test, and small handoff references in existing governance docs. Do not modify provider, frontend, API, runtime database, retry, or industrial integration code.

**Tech Stack:** Markdown, Python 3.11+, pytest, existing Phase 3 governance gate scripts.

---

## Scope

Phase 3.7 records deferred or blocked decisions only. It must not approve
provider expansion, real provider access, retry/background provider calls,
industrial integration, API behavior, frontend behavior, work orders, complex
permissions, LangGraph, or production-control behavior.

## File Structure

- Create `tests/test_phase3_deferred_decisions_register.py`: regression tests for register content and handoff references.
- Create `docs/phase3_7_deferred_decisions_register.md`: the deferred decisions register.
- Modify `README.md`: add Phase 3.7 scope summary.
- Modify `docs/phase2_roadmap.md`: add Phase 3.7 under Post-Phase-2 Planning.
- Modify `docs/phase3_entry_questions.md`: point entry questions to the Phase 3.7 register.
- Modify `docs/phase3_2_entry_questions_resolution_matrix.md`: add Phase 3.7 handoff reference.
- Modify `docs/phase3_1_1_release_readiness_checklist.md`: add Phase 3.7 as the next closeout reference.
- Modify `docs/provider_runbook.md`: add Phase 3.7 operations reference.
- Modify `docs/safety_boundaries.md`: add Phase 3.7 documentation-only boundary.
- Modify `docs/migration_log.md`: append Phase 3.7 completion evidence after verification.

### Task 1: Write Phase 3.7 Regression Test

**Files:**
- Create: `tests/test_phase3_deferred_decisions_register.py`

- [x] **Step 1: Write the failing test**

Write assertions that require the register schema fields, the focused decision
topics, persistent safety boundaries, and handoff document references.

- [x] **Step 2: Run RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_deferred_decisions_register.py -q
```

Expected result: fail because `docs/phase3_7_deferred_decisions_register.md`
does not exist and handoff documents do not reference it.

### Task 2: Add Phase 3.7 Register And References

**Files:**
- Create: `docs/phase3_7_deferred_decisions_register.md`
- Modify: `README.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/phase3_entry_questions.md`
- Modify: `docs/phase3_2_entry_questions_resolution_matrix.md`
- Modify: `docs/phase3_1_1_release_readiness_checklist.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`

- [x] **Step 1: Write the minimal documentation**

Create a Markdown register with `decision_id`, `topic`, `current_status`,
`why_deferred`, `required_owner`, `required_approval`, `safety_boundary`,
`next_phase_candidate`, `evidence_reference`, and
`default_tests_call_real_provider=false`.

- [ ] **Step 2: Run GREEN**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_deferred_decisions_register.py -q
```

Expected result: pass.

### Task 3: Verify And Commit

**Files:**
- All Phase 3.7 documentation and test files above.

- [ ] **Step 1: Run final verification commands**

Run the full command list requested for Phase 3.7:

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

Run:

```powershell
git add README.md docs tests
git commit -m "docs: add phase 3.7 deferred decisions register"
git push origin main
```
