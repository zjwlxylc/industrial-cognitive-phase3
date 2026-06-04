# Phase 3.3 Governance Gate Automation

Date: 2026-06-02

## Purpose

Phase 3.3 turns the Phase 3.2 governance decisions into a lightweight local gate
that can be run before later provider, integration, retry, permission, or
work-order planning. It is a local documentation and fixture checker only.

Phase 3.3 does not add provider capability, provider execution paths, API
behavior, frontend behavior, industrial connectors, retries, background provider
calls, work-order behavior, permission systems, or production-control behavior.

## Checker

Run:

```powershell
python scripts/phase3_governance_gate_check.py
```

For release checklist JSON:

```powershell
python scripts/phase3_governance_gate_check.py --format json
```

To validate a proposed approval record:

```powershell
python scripts/phase3_governance_gate_check.py --approval-record docs\some_real_approval_record.md --format json
```

To scan documentation for unsafe governance drift:

```powershell
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
```

The checker runs locally. It does not access the network, call a provider,
modify the runtime database, import backend runtime code, add an API, or add
frontend behavior.

## What The Gate Checks

- Phase 3.1, Phase 3.2, and Phase 3.3 governance documents exist.
- Key documents restate the persistent boundary.
- Approval records contain required fields.
- `default_tests_call_real_provider=false` remains explicit.
- Unsafe scopes fail, including real CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS,
  automatic shutdown, automatic machining-parameter changes, LangGraph, complex
  permissions, and complex work orders.
- Planning-only approval-like records can pass when they do not approve provider
  expansion or unsafe scope.
- Phase 3.4 evidence manifest documents exist.
- Documentation drift scans reject obvious unsafe authorization claims outside
  safe contexts such as `not approved`, `blocked`, or `planning-only`.

## What The Gate Cannot Prove

The gate is not a production safety system. It cannot prove plant safety,
runtime correctness, provider security, secret rotation, operator training,
network isolation, or deployment readiness.

Passing the gate does not allow a real provider, new provider adapter, broader
provider operation, retry loop, background provider call, API change, frontend
feature, CNC/PLC/SCADA connection, OPC-UA/MQTT connection, MES/ERP/CMMS
connection, work-order system, permission system, automatic shutdown, automatic
machining-parameter change, or LangGraph adoption.

## Test Fixtures

Negative and planning-only fixtures live in:

```text
tests/fixtures/phase3_approval_records/
```

They are test inputs only. They are not real approvals.

Drift fixtures live in:

```text
tests/fixtures/phase3_governance_drift/
```

They are test inputs only. They are not approvals.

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
