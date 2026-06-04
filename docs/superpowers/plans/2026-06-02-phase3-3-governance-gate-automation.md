# Phase 3.3 Governance Gate Automation Plan

Date: 2026-06-02

## Goal

Convert Phase 3.2 governance decisions into a lightweight local checker,
approval record template, test fixtures, and handoff documentation.

## Scope

- Add approval record template documentation.
- Add a local governance gate checker.
- Add negative and planning-only approval record fixtures.
- Add regression tests for required fields, unsafe scope, planning-only records,
  required documents, persistent boundary, and JSON output.
- Update handoff docs with the checker command and limits.

## Out Of Scope

- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No LangGraph.
- No provider adapter.
- No provider execution path.
- No API behavior.
- No frontend behavior.
- No retry or background provider call.
- No complex permissions or work orders.

## Verification

```powershell
python -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
python scripts/phase3_governance_gate_check.py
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
