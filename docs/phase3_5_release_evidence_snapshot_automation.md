# Phase 3.5 Release Evidence Snapshot Automation

Date: 2026-06-02

## Purpose

Phase 3.5 adds a local release evidence snapshot generator. It gathers the
current Phase 3 governance gate result, documentation drift scan result, fixture
feedback hash, Git HEAD, Git working tree status, verification command list,
rollback target, and persistent safety boundary into one JSON snapshot.

The snapshot is an evidence record only. It is not an approval record, does not
replace human review, and does not authorize provider expansion, real provider
access, industrial-system access, retries, background provider calls, API
changes, frontend features, work orders, complex permissions, or production
control.

Phase 3.5 does not add provider capability, provider execution paths, API
behavior, frontend behavior, industrial connectors, retries, background provider
calls, work-order behavior, permission systems, or production-control behavior.

## Generate A Snapshot

Print JSON to stdout:

```powershell
python scripts/phase3_release_evidence_snapshot.py
```

Write JSON to a file:

```powershell
python scripts/phase3_release_evidence_snapshot.py --output docs\phase3_5_release_evidence_snapshot.json
```

The generator runs locally. It does not access the network, call a provider,
modify the runtime database, run pytest, run node, run `rg`, add an API, or add
frontend behavior.

## What It Records

- `governance_gate`: the current local governance gate result.
- `drift_scan`: the current documentation drift scan result for `docs`.
- `fixture_feedback_hash`: the current SHA256 value for
  `fixtures/current_snapshot/feedback/interactive_feedback_records.json`.
- `git_head`: the current Git commit.
- `git_status`: current `git status --short` lines and `status_clean`.
- `verification_commands`: command references that must still be run and
  recorded as actual verification evidence.
- `default_tests_call_real_provider=false`.
- `rollback_target=v0.2.0-phase2-complete`.

If the working tree is dirty, the generator still writes the snapshot and
records `git_status.status_clean=false`.

## What It Cannot Prove

The generator is not a production safety system. The snapshot cannot prove
plant safety, provider security, real provider readiness, industrial-system
readiness, runtime correctness, operator training, network isolation, secret
rotation, or deployment readiness.

The snapshot does not replace actual execution of `pytest`, `node --check`,
fixture hash verification, the sensitive-information scan, the governance gate,
or the drift scan. It records command references and the current lightweight
gate/drift output only.

Passing or generating the snapshot does not approve real provider access,
provider expansion, new provider adapters, retry/background provider calls, API
changes, frontend features, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work
orders, complex permissions, automatic shutdown, automatic machining-parameter
changes, LangGraph, or production-control behavior.

## Related Files

```text
docs/phase3_5_1_release_evidence_snapshot_schema.md
docs/templates/phase3_release_evidence_snapshot_template.json
scripts/phase3_release_evidence_snapshot.py
tests/test_phase3_release_evidence_snapshot.py
tests/fixtures/phase3_release_evidence/
```

## Phase 3.6 Closeout Reference

Phase 3.6 records a generated closeout snapshot and a human-readable evidence
closeout record:

```text
docs/phase3_6_release_evidence_snapshot.json
docs/phase3_6_release_evidence_closeout.md
```

The closeout reference is still evidence only. It is not approval and does not
approve provider expansion, industrial-system access, retries, API changes,
frontend features, work orders, permissions, or production-control behavior.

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
