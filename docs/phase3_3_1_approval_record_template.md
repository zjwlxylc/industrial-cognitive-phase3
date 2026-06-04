# Phase 3.3.1 Approval Record Template

Date: 2026-06-02

## Purpose

Phase 3.3.1 defines the approval record shape used by the local governance gate.
It is documentation and template guidance only. It does not approve provider
expansion, add provider adapters, add provider execution paths, add API behavior,
add frontend behavior, connect industrial systems, add retries, create work
orders, create complex permissions, or add production-control behavior.

The template is not a real approval record. Without a real filled approval
record with `approval_status=approved`, provider expansion is not allowed.

## Required Fields

Every real Phase 3 approval record must include:

```text
phase_scope=<specific phase and requested scope>
approval_status=<approved, rejected, or planning_only>
approver=<named accountable owner>
provider_scope=<planning-only, manual smoke, broader operation, or adapter expansion>
secret_handling=<environment-only or approved external secret store>
audit_boundary=metadata/fingerprint-only
rollback_target=v0.2.0-phase2-complete
default_tests_call_real_provider=false
```

`default_tests_call_real_provider=false` is mandatory. Default verification must
not call a real provider.

## Provider Expansion Rule

No provider expansion is allowed unless a real, filled approval record exists
and contains `approval_status=approved` for that specific scope. A template,
placeholder, planning note, or approval-like fixture is not approval.

Planning-only records can be used to document local governance checks when they
do not approve provider expansion, new provider adapters, new provider execution
paths, retries, background calls, industrial integration, work orders, or complex
permissions.

## Blocked Scopes

The following scopes remain blocked and must fail the governance gate:

- real CNC/PLC/SCADA integration,
- OPC-UA/MQTT,
- MES/ERP/CMMS,
- automatic shutdown,
- automatic machining-parameter changes,
- LangGraph,
- complex permissions or complex work orders.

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
