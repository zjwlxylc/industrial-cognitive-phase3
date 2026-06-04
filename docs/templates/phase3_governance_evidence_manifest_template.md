# Phase 3 Governance Evidence Manifest Template

This manifest template is not approval. It is a local evidence record template
only and does not authorize provider expansion, real provider access,
industrial-system access, retries, background provider calls, API changes,
frontend features, work orders, complex permissions, automatic shutdown,
automatic machining-parameter changes, LangGraph, or production control.

```text
phase_scope=<specific phase and evidence scope>
governance_gate_result=<pass or fail with command reference>
approval_record_checked=<none, path, or not_applicable>
approval_record_status=<none, approved, rejected, planning_only, or not_applicable>
persistent_boundary_checked=<true or false>
default_tests_call_real_provider=false
fixture_feedback_hash=<SHA256 result>
sensitive_scan_result=<no matches or listed findings>
rollback_target=v0.2.0-phase2-complete
```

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
