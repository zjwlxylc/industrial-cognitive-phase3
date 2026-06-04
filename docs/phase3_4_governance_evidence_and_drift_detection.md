# Phase 3.4 Governance Evidence And Drift Detection

Date: 2026-06-02

## Purpose

Phase 3.4 adds local governance evidence manifest guidance and documentation
drift detection. It is a local documentation and fixture checker extension only.

Phase 3.4 does not add provider capability, provider execution paths, API
behavior, frontend behavior, industrial connectors, retries, background provider
calls, work-order behavior, permission systems, or production-control behavior.

## Drift Scanner

Run the existing gate:

```powershell
python scripts/phase3_governance_gate_check.py
```

Run JSON output for release evidence:

```powershell
python scripts/phase3_governance_gate_check.py --format json
```

Scan documentation for unsafe governance drift:

```powershell
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
```

Scan a single proposed document:

```powershell
python scripts/phase3_governance_gate_check.py --scan-doc docs\some_phase3_plan.md --format json
```

The scanner runs locally. It does not access the network, call a provider,
modify the runtime database, import backend runtime code, add an API, or add
frontend behavior.

## What It Can Prove

- Required Phase 3.1, Phase 3.2, Phase 3.3, and Phase 3.4 governance documents
  exist.
- Key documents restate the persistent boundary.
- Approval-like records keep required fields.
- Evidence manifests keep `default_tests_call_real_provider=false`.
- Obvious unsafe authorization claims are rejected when they appear outside safe
  contexts such as `not approved`, `blocked`, or `planning-only`.

## What It Cannot Prove

The scanner is not a production safety system. It cannot prove plant safety,
provider security, secret rotation, operator training, network isolation,
deployment readiness, or runtime correctness.

Passing the drift scan does not approve real provider access, provider
expansion, new provider adapters, retries, background provider calls, API
changes, frontend features, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work
orders, complex permissions, automatic shutdown, automatic machining-parameter
changes, LangGraph, or production-control behavior.

## Test Fixtures

Drift fixtures live in:

```text
tests/fixtures/phase3_governance_drift/
```

They are test inputs only. They are not approvals.

## Phase 3.5 Snapshot Reference

Phase 3.5 packages the current gate result, drift scan result, fixture feedback
hash, Git HEAD, working tree status, verification command references, rollback
target, and persistent safety boundary into a local JSON evidence snapshot:

```powershell
python scripts/phase3_release_evidence_snapshot.py
```

The snapshot is evidence only. It is not an approval record and does not
approve provider expansion, new provider adapters, real provider access,
industrial-system access, retries, background provider calls, API changes,
frontend features, work orders, complex permissions, or production control.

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
