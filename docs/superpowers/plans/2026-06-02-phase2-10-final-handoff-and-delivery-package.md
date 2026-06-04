# Phase 2.10 Final Handoff And Delivery Package Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close Phase 2 with a complete delivery package, final verification record, provider runbook, and Phase 3 entry questions without implementing Phase 3.

**Architecture:** Keep Phase 2.10 documentation-focused. Add a docs regression test that proves the closeout package exists and preserves the safety boundary, then create the closeout record, provider runbook, Phase 2 demo script, and Phase 3 entry questions. Update the existing project index documents surgically.

**Tech Stack:** pytest for documentation regression, Markdown project docs, existing FastAPI/static app verification commands.

---

## Assumptions

- Phase 2.1 through Phase 2.9 are already implemented in the current working tree.
- Phase 2.10 does not add provider execution paths, UI features, or API behavior.
- The delivery package should record current verification results after final commands run.
- Phase 3 questions are planning input only and must not implement Phase 3.

## Success Criteria

- `docs/phase2_10_final_handoff_and_delivery_package.md` exists and records final verification.
- `docs/provider_runbook.md` exists and documents default provider state, fake provider demos, manual smoke prerequisites, audit queries, and safety boundaries.
- `docs/phase3_entry_questions.md` exists and defines Phase 3 questions without implementing Phase 3.
- `docs/phase2_demo_script.md` exists and reflects the Phase 2 candidate/provider workflow.
- README, API contract, migration log, acceptance checklist, roadmap, and safety boundaries reference Phase 2.10.
- Verification commands pass and fixture hash remains unchanged.

## Task 1: RED Documentation Regression

**Files:**
- Modify: `tests/test_mvp_api.py`

- [ ] **Step 1: Add failing docs completeness test**

Add `test_phase2_10_delivery_package_documents_final_handoff` asserting:

```python
closeout = Path("docs/phase2_10_final_handoff_and_delivery_package.md")
runbook = Path("docs/provider_runbook.md")
phase3 = Path("docs/phase3_entry_questions.md")
demo = Path("docs/phase2_demo_script.md")
```

Each file must exist. Combined content must include:

```text
Phase 2.10
provider runbook
Phase 3 entry questions
pytest -q
node --check backend\\app\\static\\app.js
F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48
No real CNC/PLC/SCADA integration
Default tests must not call a real provider
```

- [ ] **Step 2: Verify RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_phase2_10_delivery_package_documents_final_handoff -q
```

Expected: FAIL because Phase 2.10 delivery docs do not exist yet.

## Task 2: Delivery Documents

**Files:**
- Create: `docs/phase2_10_final_handoff_and_delivery_package.md`
- Create: `docs/provider_runbook.md`
- Create: `docs/phase3_entry_questions.md`
- Create: `docs/phase2_demo_script.md`

- [ ] **Step 1: Create closeout record**

Document completed phases, final verification commands, default provider state,
fixture hash, sensitive scan, and safety boundary.

- [ ] **Step 2: Create provider runbook**

Document default deterministic mode, fake provider demo modes, manual smoke
prerequisites, audit query/export, manual smoke limit, no-retry policy, and
secret handling.

- [ ] **Step 3: Create Phase 3 questions**

Define planning questions for Phase 3 around governance, real-provider
operations, product scope, deployment, security, and industrial integration
without implementing any Phase 3 feature.

- [ ] **Step 4: Create Phase 2 demo script**

Document a local demo path covering event review, candidate generation, quality
review, provider audit filters/export, manual smoke readiness, and safety
talking points.

- [ ] **Step 5: Verify GREEN**

Run the targeted docs test and confirm it passes.

## Task 3: Existing Doc Index Updates

**Files:**
- Modify: `README.md`
- Modify: `docs/api_contract.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/mvp_acceptance_checklist.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/safety_boundaries.md`

- [ ] **Step 1: Add Phase 2.10 scope references**

Update each file with a short Phase 2.10 closeout section.

- [ ] **Step 2: Avoid unrelated rewrites**

Keep edits additive and do not restructure older phases.

## Task 4: Final Verification

**Files:**
- Update: `docs/phase2_10_final_handoff_and_delivery_package.md`

- [ ] **Step 1: Run final commands**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
```

- [ ] **Step 2: Record results**

Update the closeout record with the observed pass count, fixture hash, sensitive scan result, and default provider state.

## Self-Review Checklist

- [ ] Phase 2.10 adds no new provider execution path.
- [ ] Phase 3 questions are planning only.
- [ ] Final verification results are fresh.
- [ ] Safety boundary remains explicit.
- [ ] MVP/PoC reference directories are not modified.
