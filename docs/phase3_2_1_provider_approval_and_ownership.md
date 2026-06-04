# Phase 3.2.1 Provider Approval And Ownership

Date: 2026-06-02

## Purpose

Phase 3.2.1 defines governance ownership for provider-related decisions. It is
planning and decision documentation only. It does not add provider capability,
provider execution paths, API behavior, frontend behavior, industrial
connectors, retry logic, work-order behavior, permission systems, or
production-control behavior.

## Approval Gate

Any broader real-provider operation requires an explicit approval record before any
implementation begins.

Minimum approval record fields:

```text
phase_scope=<specific phase and provider operation>
approval_status=approved
approver=<named accountable owner>
provider_scope=<manual smoke, broader operation, or adapter expansion>
secret_handling=<environment-only or approved external secret store>
audit_boundary=metadata/fingerprint-only
rollback_target=v0.2.0-phase2-complete
default_tests_call_real_provider=false
```

Without this explicit approval record, no provider expansion is approved.

## Ownership Model

The governance owners are roles for decision accountability. They do not create
a complex permission system.

```text
provider configuration owner: approves provider name, vendor, base URL, model, and default-disabled posture.
secret rotation owner: owns API-key rotation process outside the repository.
manual smoke approval owner: approves each intentional manual smoke window.
audit evidence owner: verifies metadata/fingerprint-only persistence and export.
release readiness owner: verifies default tests, fixture hash, sensitive-information scan, and rollback target.
```

## Allowed In Phase 3.2

- Document approval requirements.
- Document ownership boundaries.
- Classify Phase 3 entry questions.
- Keep manual smoke approval explicit and operator-owned.
- Keep provider output as draft candidate review-support material only.

## Blocked Pending Explicit Approval

- Broader real-provider operation.
- New provider adapters.
- New provider execution paths.
- Automatic provider retries or background provider calls.
- OPC-UA/MQTT, MES/ERP/CMMS, CNC/PLC/SCADA, or other plant-system integration.
- Automatic shutdown or machining-parameter changes.
- Complex work orders or complex permission systems.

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
