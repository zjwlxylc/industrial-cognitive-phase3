# Phase 3.2 Governance Decision Pack Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Complete Phase 3.2 as a governance decision package without adding provider, runtime, frontend, industrial integration, retry, work-order, or permission capability.

**Architecture:** Keep Phase 3.2 documentation-only. Add four focused governance docs, wire them into the existing Phase 3.1 and handoff docs, and protect the boundary with docs regression tests.

**Tech Stack:** Markdown documentation, pytest docs regression coverage, existing Phase 2 Python test suite.

---

## Scope Boundary

Phase 3.2 does not add provider capability, provider execution paths, API
behavior, frontend behavior, industrial connectors, retries, work-order
behavior, permission systems, or production-control behavior.

## Files

- Create: `docs/phase3_2_1_provider_approval_and_ownership.md`
- Create: `docs/phase3_2_2_audit_security_and_retention_policy.md`
- Create: `docs/phase3_2_3_provider_operations_policy.md`
- Create: `docs/phase3_2_entry_questions_resolution_matrix.md`
- Modify: `README.md`
- Modify: `docs/phase2_10_final_handoff_and_delivery_package.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/phase3_entry_questions.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`
- Modify: `tests/test_mvp_api.py`

### Task 1: Write Docs Regression Tests

- [x] **Step 1: Add tests first**

Add focused tests for:

```text
test_phase3_2_1_provider_approval_and_ownership_gates_expansion
test_phase3_2_2_audit_security_retention_policy_keeps_sanitized_boundary
test_phase3_2_3_provider_operations_policy_keeps_manual_smoke_only
test_phase3_2_entry_questions_resolution_matrix_classifies_scope
```

- [x] **Step 2: Run tests and verify red**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_mvp_api.py::test_phase3_2_1_provider_approval_and_ownership_gates_expansion tests\test_mvp_api.py::test_phase3_2_2_audit_security_retention_policy_keeps_sanitized_boundary tests\test_mvp_api.py::test_phase3_2_3_provider_operations_policy_keeps_manual_smoke_only tests\test_mvp_api.py::test_phase3_2_entry_questions_resolution_matrix_classifies_scope -q
```

Expected: four failures because the Phase 3.2 docs do not exist yet.

### Task 2: Create Governance Docs

- [x] **Step 1: Create provider approval and ownership doc**

Document approval record fields, ownership roles, allowed planning work, and
blocked provider expansion.

- [x] **Step 2: Create audit security and retention policy**

Document retention window, metadata/fingerprint-only audit boundary, evidence to
retain, and evidence not to retain.

- [x] **Step 3: Create provider operations policy**

Document manual smoke as the only real-provider execution path, retries absent,
current smoke limit, and operator-facing failure remediation.

- [x] **Step 4: Create entry questions resolution matrix**

Classify Phase 3 entry questions as answered in Phase 3.2, deferred with
reason, or blocked pending explicit approval.

### Task 3: Wire Phase 3.2 Into Existing Docs

- [x] **Step 1: Update handoff/index docs**

Update README, Phase 2.10 handoff, roadmap, Phase 3 entry questions, provider
runbook, safety boundaries, and migration log with Phase 3.2 references.

- [x] **Step 2: Run focused tests and verify green**

Run the same focused pytest command from Task 1.

Expected: four tests pass.

### Task 4: Final Verification

- [x] **Step 1: Run full pytest**

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
```

- [x] **Step 2: Run JavaScript syntax check**

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
```

- [x] **Step 3: Verify fixture hash**

```powershell
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected hash:

```text
F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48
```

- [x] **Step 4: Run sensitive-information scan**

```powershell
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
```

Expected: no checked-in API key, Bearer token, or real Authorization header.
