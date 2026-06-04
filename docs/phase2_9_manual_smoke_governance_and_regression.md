# Phase 2.9 Manual Smoke Governance And Regression

Date: 2026-06-02

## Scope

Phase 2.9 hardens provider runtime governance:

- explicit manual smoke attempts are limited to one per event in the current
  runtime SQLite database,
- repeated manual smoke attempts return `429` before provider transport is
  called,
- provider audit rows record `trigger_source`,
- Candidate tab displays provider audit source and the manual smoke limit,
- provider regression expectations are documented for readiness, manual smoke,
  fallback, audit query, and export behavior.

## Runtime Behavior

Manual smoke endpoint:

```text
POST /api/events/{event_id}/provider-smoke-test
```

Allowed behavior:

```text
first manual smoke attempt for an event -> normal Phase 2.5 behavior
second manual smoke attempt for the same event -> 429
```

The limit counts explicit manual smoke attempts only. Normal candidate report
generation and its deterministic fallback audit rows do not consume the manual
smoke limit.

Provider audit rows now expose:

```text
trigger_source = candidate_report
trigger_source = manual_smoke
```

## Regression Matrix

| Area | Expected Behavior |
| --- | --- |
| Provider readiness | `GET /api/provider/status` reports readiness booleans and blockers without exposing secrets. |
| Normal candidate endpoint | `POST /api/events/{event_id}/candidate-report` does not call real-provider transport when `real_provider_v1` is configured. |
| Manual smoke endpoint | One explicit per-event smoke attempt may create one draft candidate report. |
| Repeated manual smoke | Second explicit smoke attempt for the same event returns `429` before provider transport. |
| Fallback | Missing readiness, provider errors, timeout, invalid response, or unavailable provider use deterministic fallback when configured. |
| Audit query | Provider audit JSON remains sanitized and includes `trigger_source`. |
| Audit export | Provider audit Markdown remains sanitized and includes `trigger_source`. |
| Retry policy | No automatic retry loop is introduced in Phase 2.9. |

## Safety Boundary

Phase 2.9 does not add production provider integration or external industrial
system connectivity.

The system still does not:

- connect to real CNC/PLC/SCADA,
- perform automatic shutdown,
- automatically change machining parameters,
- connect OPC-UA/MQTT,
- connect MES/ERP/CMMS,
- add complex work orders or permissions,
- introduce LangGraph,
- let LLM/Agent output participate in deterministic anomaly detection,
- let LLM/Agent output participate in final safety review.

## Verification

Planned verification:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
```
