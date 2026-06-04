# Phase 3.6 Release Evidence Closeout Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the Phase 3.5 release evidence snapshot generator into a Phase 3.6 closeout record with a generated local evidence snapshot, documented verification results, and explicit limits on what the evidence proves.

**Architecture:** Keep Phase 3.6 documentation-only plus evidence-artifact-only. Reuse `scripts/phase3_release_evidence_snapshot.py`; do not add provider adapters, provider execution paths, API behavior, frontend behavior, runtime database behavior, retries, industrial connectors, work orders, permission systems, or production-control behavior.

**Tech Stack:** Python 3.11+, pytest, existing Phase 3 governance gate checker, Markdown, JSON.

---

## Scope

Phase 3.6 is release evidence closeout. It should produce a versioned local evidence record that a reviewer can inspect later.

Phase 3.6 must not:
- connect to real CNC/PLC/SCADA,
- add automatic shutdown,
- add automatic machining-parameter changes,
- connect OPC-UA/MQTT,
- connect MES/ERP/CMMS,
- introduce LangGraph,
- add or broaden provider adapters,
- add provider execution paths,
- add API behavior,
- add frontend behavior,
- add retry/background provider calls,
- add complex work orders or complex permissions,
- make default tests call a real provider.

## File Structure

- Create `docs/phase3_6_release_evidence_closeout.md`: human-readable closeout record for Phase 3.6.
- Create `docs/phase3_6_release_evidence_snapshot.json`: generated evidence snapshot from `scripts/phase3_release_evidence_snapshot.py`.
- Create `tests/test_phase3_release_evidence_closeout.py`: documentation/evidence regression tests for the closeout record and snapshot.
- Modify `README.md`: add a short Phase 3.6 scope entry.
- Modify `docs/phase2_roadmap.md`: add Phase 3.6 under Post-Phase-2 Planning.
- Modify `docs/phase3_1_1_release_readiness_checklist.md`: mark Phase 3.6 evidence snapshot as a closeout reference.
- Modify `docs/phase3_5_release_evidence_snapshot_automation.md`: add Phase 3.6 handoff link.
- Modify `docs/provider_runbook.md`: add Phase 3.6 evidence closeout reference.
- Modify `docs/safety_boundaries.md`: add Phase 3.6 evidence-only boundary.
- Modify `docs/migration_log.md`: append Phase 3.6 completion entry after verification.

Do not modify `backend/`, runtime database code, provider services, frontend static assets, or API routes.

### Task 1: Write Phase 3.6 Documentation Regression Tests

**Files:**
- Create: `tests/test_phase3_release_evidence_closeout.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_phase3_release_evidence_closeout.py` with:

```python
import json
from pathlib import Path


CLOSEOUT_DOC = Path("docs/phase3_6_release_evidence_closeout.md")
SNAPSHOT_JSON = Path("docs/phase3_6_release_evidence_snapshot.json")


def test_phase3_6_closeout_doc_records_evidence_scope_and_limits() -> None:
    text = CLOSEOUT_DOC.read_text(encoding="utf-8")

    required_phrases = [
        "Phase 3.6 Release Evidence Closeout",
        "docs/phase3_6_release_evidence_snapshot.json",
        "python scripts/phase3_release_evidence_snapshot.py --output docs\\phase3_6_release_evidence_snapshot.json",
        "not an approval record",
        "not a production safety system",
        "does not approve provider expansion",
        "does not approve industrial-system access",
        "does not replace actual execution of pytest, node, rg, governance gate, or drift scan",
        "default_tests_call_real_provider=false",
        "No real CNC/PLC/SCADA integration.",
        "No automatic shutdown.",
        "No automatic machining-parameter changes.",
        "No OPC-UA/MQTT.",
        "No MES/ERP/CMMS.",
        "No LangGraph.",
    ]
    for phrase in required_phrases:
        assert phrase in text


def test_phase3_6_snapshot_artifact_contains_required_evidence() -> None:
    payload = json.loads(SNAPSHOT_JSON.read_text(encoding="utf-8"))

    assert payload["phase_scope"] == "Phase 3.5 release evidence snapshot automation"
    assert payload["default_tests_call_real_provider"] is False
    assert payload["governance_gate"]["passed"] is True
    assert payload["drift_scan"]["passed"] is True
    assert payload["fixture_feedback_hash"]["sha256"] == "F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48"
    assert payload["rollback_target"] == "v0.2.0-phase2-complete"
    assert "python -m pytest -q" in payload["verification_commands"]
    assert "node --check backend\\app\\static\\app.js" in payload["verification_commands"]
    assert "python scripts/phase3_release_evidence_snapshot.py" in payload["verification_commands"]
    assert "status_clean" in payload["git_status"]
    assert isinstance(payload["git_status"]["short"], list)
```

- [ ] **Step 2: Run RED**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_release_evidence_closeout.py -q
```

Expected: FAIL because `docs/phase3_6_release_evidence_closeout.md` and `docs/phase3_6_release_evidence_snapshot.json` do not exist yet.

### Task 2: Generate The Phase 3.6 Snapshot Artifact

**Files:**
- Create: `docs/phase3_6_release_evidence_snapshot.json`

- [ ] **Step 1: Generate the evidence snapshot**

Run from `industrial-cognitive-phase2`:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\phase3_release_evidence_snapshot.py --output docs\phase3_6_release_evidence_snapshot.json
```

Expected: exit code 0 and `docs/phase3_6_release_evidence_snapshot.json` exists.

The snapshot may record `git_status.status_clean=false` because Phase 3.6 files are being created. This is acceptable evidence. Do not edit the snapshot to fake a clean working tree.

- [ ] **Step 2: Inspect the snapshot**

Run:

```powershell
Get-Content docs\phase3_6_release_evidence_snapshot.json
```

Expected:
- `default_tests_call_real_provider` is `false`.
- `governance_gate.passed` is `true`.
- `drift_scan.passed` is `true`.
- `fixture_feedback_hash.sha256` is `F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48`.
- `verification_commands` contains the full release verification command list.

### Task 3: Write The Phase 3.6 Closeout Document

**Files:**
- Create: `docs/phase3_6_release_evidence_closeout.md`

- [ ] **Step 1: Create the closeout document**

Create `docs/phase3_6_release_evidence_closeout.md` with these sections:

```markdown
# Phase 3.6 Release Evidence Closeout

Date: 2026-06-03

## Purpose

Phase 3.6 closes the release evidence loop started in Phase 3.5. It records a generated local evidence snapshot and the verification commands that must remain separate release evidence.

Phase 3.6 is evidence documentation only. It does not add provider capability, provider execution paths, API behavior, frontend behavior, industrial connectors, retries, background provider calls, work-order behavior, permission systems, or production-control behavior.

## Evidence Snapshot

Snapshot path:

```text
docs/phase3_6_release_evidence_snapshot.json
```

Generation command:

```powershell
python scripts/phase3_release_evidence_snapshot.py --output docs\phase3_6_release_evidence_snapshot.json
```

The snapshot records the current governance gate result, documentation drift scan result, fixture feedback hash, Git HEAD, Git working tree status, verification command references, rollback target, and persistent safety boundary.

If `git_status.status_clean=false`, the dirty status must be read as generation-time evidence, not as a failed snapshot. The snapshot should not be edited manually to hide generated closeout files.

## Verification Commands To Execute Separately

```powershell
python -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
python scripts/phase3_governance_gate_check.py
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
python scripts/phase3_release_evidence_snapshot.py
```

## What This Evidence Can Prove

- The local governance gate result at snapshot generation time.
- The documentation drift scan result at snapshot generation time.
- The fixture feedback hash recorded by the snapshot.
- The Git HEAD and working tree status recorded by the snapshot.
- The release verification command list was captured.
- `default_tests_call_real_provider=false` remains explicit.

## What This Evidence Cannot Prove

This closeout is not an approval record and not a production safety system.

It does not prove plant safety, provider security, real provider readiness, industrial-system readiness, runtime correctness, operator training, network isolation, secret rotation, or deployment readiness.

It does not approve provider expansion, real provider access, new provider adapters, retry/background provider calls, API changes, frontend features, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work orders, complex permissions, automatic shutdown, automatic machining-parameter changes, LangGraph, or production-control behavior.

It does not replace actual execution of pytest, node, rg, governance gate, or drift scan.

## Persistent Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.
Provider output remains draft candidate review-support material only.
```

- [ ] **Step 2: Run GREEN for closeout tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_release_evidence_closeout.py -q
```

Expected: PASS.

### Task 4: Wire Phase 3.6 Into Existing Documentation

**Files:**
- Modify: `README.md`
- Modify: `docs/phase2_roadmap.md`
- Modify: `docs/phase3_1_1_release_readiness_checklist.md`
- Modify: `docs/phase3_5_release_evidence_snapshot_automation.md`
- Modify: `docs/provider_runbook.md`
- Modify: `docs/safety_boundaries.md`
- Modify: `docs/migration_log.md`

- [ ] **Step 1: Update `README.md`**

Add a `Phase 3.6 Scope` section after `Phase 3.5 Scope`. Include:
- `docs/phase3_6_release_evidence_closeout.md`,
- `docs/phase3_6_release_evidence_snapshot.json`,
- `tests/test_phase3_release_evidence_closeout.py`,
- evidence-only language,
- no provider/API/frontend/runtime expansion.

- [ ] **Step 2: Update `docs/phase2_roadmap.md`**

Add `Phase 3.6: Release Evidence Closeout` after Phase 3.5. Set status to `planning complete` before implementation and update to `implemented` during execution closeout if this plan is executed in the same round.

Scope text:

```text
- generated local release evidence snapshot,
- closeout record for gate, drift, fixture hash, Git HEAD/status, and verification command references,
- no provider expansion, industrial integration, production provider operation, retry/background provider calls, API behavior, frontend behavior, work-order behavior, permission system, or equipment-control behavior.
```

- [ ] **Step 3: Update `docs/phase3_1_1_release_readiness_checklist.md`**

Add a checklist item:

```markdown
- [ ] Confirm `docs/phase3_6_release_evidence_snapshot.json` and `docs/phase3_6_release_evidence_closeout.md` are present before Phase 3 release-evidence closeout.
```

- [ ] **Step 4: Update `docs/phase3_5_release_evidence_snapshot_automation.md`**

Add a `Phase 3.6 Closeout Reference` section pointing to:

```text
docs/phase3_6_release_evidence_snapshot.json
docs/phase3_6_release_evidence_closeout.md
```

- [ ] **Step 5: Update `docs/provider_runbook.md`**

Add a `Phase 3.6 Release Evidence Closeout` section. State that it is local evidence documentation only and does not call a provider, access the network, modify the runtime database, or approve provider/industrial expansion.

- [ ] **Step 6: Update `docs/safety_boundaries.md`**

Add a Phase 3.6 boundary section. Repeat that the closeout does not prove production safety and does not approve provider expansion or industrial-system access.

- [ ] **Step 7: Update `docs/migration_log.md`**

Append a Phase 3.6 entry after final verification. Record the actual verification results observed in Task 5.

### Task 5: Final Verification

**Files:**
- No additional files.

- [ ] **Step 1: Run focused tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests\test_phase3_release_evidence_closeout.py tests\test_phase3_release_evidence_snapshot.py tests\test_phase3_governance_gate.py -q
```

Expected: PASS.

- [ ] **Step 2: Run full release verification**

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

Expected:
- pytest passes with no failures.
- Node syntax check exits 0.
- fixture SHA256 is `F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48`.
- sensitive scan has no real secret matches. `rg` exit code 1 with no output means no matches.
- governance gate prints `PASS phase3 governance gate`.
- docs drift scan JSON contains `"passed": true`.
- snapshot CLI prints valid JSON.

- [ ] **Step 3: Inspect Git scope**

Run:

```powershell
git diff --stat
git diff --check
git status -sb
```

Expected:
- changed files are limited to Phase 3.6 docs, Phase 3.6 snapshot artifact, Phase 3.6 tests, and existing handoff references,
- `git diff --check` reports no whitespace errors.

### Task 6: Version Control

**Files:**
- Stage all Phase 3.6 files and documentation updates.

- [ ] **Step 1: Commit**

Run:

```powershell
git add README.md docs\phase2_roadmap.md docs\phase3_1_1_release_readiness_checklist.md docs\phase3_5_release_evidence_snapshot_automation.md docs\phase3_6_release_evidence_closeout.md docs\phase3_6_release_evidence_snapshot.json docs\provider_runbook.md docs\safety_boundaries.md docs\migration_log.md tests\test_phase3_release_evidence_closeout.py
git commit -m "docs: add phase 3.6 release evidence closeout"
```

Expected: commit succeeds.

- [ ] **Step 2: Push**

Run:

```powershell
git push origin main
git status -sb
git log -1 --oneline
git rev-parse HEAD
```

Expected:
- push succeeds,
- `main...origin/main` is clean,
- latest commit message is `docs: add phase 3.6 release evidence closeout`.
