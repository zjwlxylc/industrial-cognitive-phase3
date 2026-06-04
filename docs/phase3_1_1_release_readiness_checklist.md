# Phase 3.1.1 Release Readiness Checklist

Date: 2026-06-02

## Purpose

Phase 3.1.1 turns the Phase 3.1 release baseline into an executable readiness
checklist. It is documentation and governance only. It does not add runtime
behavior, provider capability, frontend behavior, industrial connectors, retry
logic, work-order behavior, permission systems, or production-control behavior.

## Release Baseline

```text
release_baseline=v0.2.0-phase2-complete
release_url=https://github.com/zjwlxylc/industrial-cognitive-project/releases/tag/v0.2.0-phase2-complete
rollback_target=v0.2.0-phase2-complete
```

Rollback means returning to the Phase 2 complete release baseline and its last
verified deterministic-local default posture.

## Default Provider State

Expected default posture before release readiness signoff:

```text
configured_provider=deterministic_local_v1
live_provider_enabled=False
fallback_provider=deterministic_local_v1
network_model_calls_enabled=False
network_call_allowed=False
readiness_blockers=[]
```

Default tests must not call a real provider.

## Verification Commands

Run these commands from the project root:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
python scripts/phase3_governance_gate_check.py
python scripts/phase3_governance_gate_check.py --format json
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
python scripts/phase3_release_evidence_snapshot.py
```

Expected fixture feedback hash:

```text
F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48
```

The final command is the sensitive-information scan. It should produce no
checked-in API key, Bearer token, or real Authorization header matches.

## Readiness Checklist

- [ ] Confirm the release baseline is `v0.2.0-phase2-complete`.
- [ ] Confirm rollback points to `v0.2.0-phase2-complete`.
- [ ] Confirm default provider state remains deterministic and local.
- [ ] Confirm `network_call_allowed=False` under default settings.
- [ ] Run `pytest -q` and record the result.
- [ ] Run `node --check backend\app\static\app.js` and record the result.
- [ ] Run fixture hash verification and compare it to the expected SHA256.
- [ ] Run the sensitive-information scan and record that no real secret pattern
  was found.
- [ ] Run the local governance gate and record the result.
- [ ] Run the governance gate JSON output and save the evidence reference.
- [ ] Run the documentation drift scan and record that no unsafe authorization
  claim was found.
- [ ] Generate the Phase 3.5 release evidence snapshot and record the snapshot
  path or stdout capture.
- [ ] Confirm `docs/phase3_6_release_evidence_snapshot.json` and
  `docs/phase3_6_release_evidence_closeout.md` are present before Phase 3
  release-evidence closeout.
- [ ] Confirm `docs/phase3_7_deferred_decisions_register.md` is present before
  Phase 3 deferred-decision handoff.
- [ ] Confirm manual real-provider smoke remains outside default verification.
- [ ] Confirm no new provider execution path or industrial connector was added.

## Hard Boundary Checklist

- [ ] No real CNC/PLC/SCADA integration.
- [ ] No automatic shutdown.
- [ ] No automatic machining-parameter changes.
- [ ] No OPC-UA/MQTT.
- [ ] No MES/ERP/CMMS.
- [ ] No LangGraph.
- [ ] No LLM/Agent participation in deterministic anomaly detection.
- [ ] No LLM/Agent participation in final safety review.
- [ ] Default tests must not call a real provider.
- [ ] Provider output remains draft candidate review-support material only.
