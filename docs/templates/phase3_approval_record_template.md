# Phase 3 Approval Record Template

This template is not a real approval record. It must not be treated as approval
for provider expansion, industrial integration, retries, background provider
calls, new APIs, frontend features, work orders, permissions, or production
control.

Copy this shape into a separate approval record only when a specific scope has a
named accountable approver. Leave `default_tests_call_real_provider=false`.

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

Blocked scopes:

- real CNC/PLC/SCADA integration,
- OPC-UA/MQTT,
- MES/ERP/CMMS,
- automatic shutdown,
- automatic machining-parameter changes,
- LangGraph,
- complex permissions or complex work orders.

Persistent boundary:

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
