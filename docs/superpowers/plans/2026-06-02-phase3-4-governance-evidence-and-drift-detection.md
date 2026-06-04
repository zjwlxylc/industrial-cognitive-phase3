# Phase 3.4 Governance Evidence And Drift Detection Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add local governance evidence manifests and documentation drift detection so later Phase 3 work cannot silently imply unsafe provider expansion or industrial-system access.

**Architecture:** Extend the existing local `scripts/phase3_governance_gate_check.py` checker with Markdown drift scanning and Phase 3.4 required document checks. Keep all behavior filesystem-only: no backend imports, no network access, no provider call, and no runtime database writes. Add focused fixtures and docs that document what evidence proves and what it cannot authorize.

**Tech Stack:** Python standard library, pytest, Markdown documentation, existing PowerShell verification commands.

---

## File Structure

- Modify `scripts/phase3_governance_gate_check.py`: add drift scan result model, safe-context filtering, `--scan-doc`, `--scan-docs`, and Phase 3.4 required docs.
- Modify `tests/test_phase3_governance_gate.py`: add tests for unsafe drift, safe planning text, CLI drift scan JSON, and Phase 3.4 required docs.
- Create `tests/fixtures/phase3_governance_drift/unsafe_doc_claim.md`: unsafe approval-like documentation drift fixture.
- Create `tests/fixtures/phase3_governance_drift/safe_planning_doc.md`: safe planning-only and blocked-scope fixture.
- Create `docs/phase3_4_1_governance_evidence_manifest.md`: required evidence manifest field documentation.
- Create `docs/templates/phase3_governance_evidence_manifest_template.md`: reusable evidence manifest template.
- Create `docs/phase3_4_governance_evidence_and_drift_detection.md`: handoff record and command reference.
- Modify `README.md`, `docs/phase2_roadmap.md`, `docs/provider_runbook.md`, `docs/safety_boundaries.md`, `docs/migration_log.md`, `docs/phase3_1_1_release_readiness_checklist.md`, and `docs/phase3_3_governance_gate_automation.md`: wire Phase 3.4 into existing handoff docs.

### Task 1: Drift Scanner Tests

**Files:**
- Modify: `tests/test_phase3_governance_gate.py`
- Create: `tests/fixtures/phase3_governance_drift/unsafe_doc_claim.md`
- Create: `tests/fixtures/phase3_governance_drift/safe_planning_doc.md`

- [ ] **Step 1: Write failing tests**

Add tests that import `scan_document_for_drift`, call it against both fixtures, and exercise CLI `--scan-docs`.

- [ ] **Step 2: Run tests to verify RED**

Run:

```powershell
python -m pytest tests\test_phase3_governance_gate.py -q
```

Expected: fail because `scan_document_for_drift` and CLI scan flags are not implemented.

### Task 2: Drift Scanner Implementation

**Files:**
- Modify: `scripts/phase3_governance_gate_check.py`

- [ ] **Step 1: Implement minimal scan model and scanner**

Add a dataclass with `path`, `passed`, and `failures`. Scan Markdown line by line for unsafe authorization claims while allowing safe contexts containing `not approved`, `does not approve`, `blocked`, `blocked pending explicit approval`, `planning-only`, or `no provider expansion`.

- [ ] **Step 2: Add CLI flags**

Support:

```powershell
python scripts\phase3_governance_gate_check.py --scan-doc docs\some_doc.md --format json
python scripts\phase3_governance_gate_check.py --scan-docs docs --format json
```

- [ ] **Step 3: Run tests to verify GREEN**

Run:

```powershell
python -m pytest tests\test_phase3_governance_gate.py -q
```

Expected: pass.

### Task 3: Evidence Manifest Docs

**Files:**
- Create: `docs/phase3_4_1_governance_evidence_manifest.md`
- Create: `docs/templates/phase3_governance_evidence_manifest_template.md`
- Create: `docs/phase3_4_governance_evidence_and_drift_detection.md`
- Modify: `scripts/phase3_governance_gate_check.py`
- Modify: `tests/test_phase3_governance_gate.py`

- [ ] **Step 1: Add tests for required Phase 3.4 docs**

Assert the gate requires Phase 3.4 documents and the manifest template contains `default_tests_call_real_provider=false` plus language that the manifest is not approval.

- [ ] **Step 2: Run tests to verify RED**

Expected: fail because Phase 3.4 docs do not exist.

- [ ] **Step 3: Add docs and update required document lists**

Create the manifest docs and include Phase 3.4 files in checker required-document and persistent-boundary checks.

- [ ] **Step 4: Run tests to verify GREEN**

Expected: pass.

### Task 4: Handoff Wiring

**Files:**
- Modify: `README.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`
- Modify: `docs/phase3_1_1_release_readiness_checklist.md`
- Modify: `docs/phase3_3_governance_gate_automation.md`

- [ ] **Step 1: Update docs with Phase 3.4 command references**

Record:

```powershell
python scripts/phase3_governance_gate_check.py
python scripts/phase3_governance_gate_check.py --format json
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
```

- [ ] **Step 2: Restate limits**

Document that drift detection is local governance evidence only and does not authorize real provider access, industrial-system connection, retries, background provider calls, API changes, frontend features, work orders, complex permissions, or production-control behavior.

### Task 5: Verification And Commit

**Files:**
- All Phase 3.4 files.

- [ ] **Step 1: Run final verification**

```powershell
python -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
python scripts/phase3_governance_gate_check.py
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
```

- [ ] **Step 2: Commit and push**

```powershell
git add README.md docs scripts tests
git commit -m "docs: add phase 3.4 governance evidence drift detection"
git push origin main
```

## Self-Review

- Spec coverage: covers evidence manifest, drift scanner, release checklist wiring, safety boundary handoff, tests, and verification.
- Placeholder scan: no placeholder implementation steps are left.
- Type consistency: planned scanner names match the expected imports and CLI behavior.
