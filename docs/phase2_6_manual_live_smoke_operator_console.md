# Phase 2.6 Manual Live Smoke Operator Console

Date: 2026-06-02

## Scope

Phase 2.6 exposes the Phase 2.5 manual smoke readiness and explicit smoke path
in the local operator UI. It remains an engineer-controlled review-support
workflow, not production provider integration.

## Frontend Behavior

The Candidate tab now shows:

```text
adapter_available
live_mode_enabled
secret_present
base_url_present
model_present
manual_smoke_flag_enabled
network_call_allowed
readiness_blockers
```

The tab also includes a `Manual smoke` button. It is disabled unless
`network_call_allowed=true`.

Before sending a smoke request, the UI asks the operator to confirm that the
action:

```text
Creates one draft candidate report only.
Does not control equipment.
Does not store raw prompts, raw responses, API keys, or Authorization headers.
```

## API Used

```text
POST /api/events/{event_id}/provider-smoke-test
```

The existing normal candidate endpoint remains separate:

```text
POST /api/events/{event_id}/candidate-report
```

It must not call `real_provider_v1` live transport.

## Safety Boundary

Phase 2.6 does not add:

```text
Real CNC/PLC/SCADA integration.
Automatic shutdown.
Automatic machining-parameter changes.
OPC-UA/MQTT.
MES/ERP/CMMS.
Complex work orders or complex permissions.
LangGraph.
LLM/Agent participation in deterministic anomaly detection.
LLM/Agent participation in final safety review.
```

Provider output can only create `draft` candidate review-support material.
