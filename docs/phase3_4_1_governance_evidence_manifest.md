# Phase 3.4.1 Governance Evidence Manifest

Date: 2026-06-02

## Purpose

Phase 3.4.1 defines the release evidence manifest shape for local governance
checks. It is evidence documentation only. It does not add provider capability,
provider execution paths, API behavior, frontend behavior, industrial
connectors, retries, background provider calls, work-order behavior, permission
systems, or production-control behavior.

The manifest is not approval. It must not be treated as an approval record and
must not authorize provider expansion, new provider adapters, real provider
access, industrial-system access, retries, background provider calls, API
changes, frontend features, work orders, complex permissions, or production
control.

## Required Fields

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

`default_tests_call_real_provider=false` remains mandatory evidence. The
manifest records verification evidence; it does not change the approval gate.

## Evidence Commands

```powershell
python scripts/phase3_governance_gate_check.py
python scripts/phase3_governance_gate_check.py --format json
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
python -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
```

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
