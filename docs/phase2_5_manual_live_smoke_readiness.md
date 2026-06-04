# Phase 2.5 Manual Live Smoke Readiness

Date: 2026-06-02

## Scope

Phase 2.5 adds manual live smoke readiness and a single-event operator-controlled
smoke endpoint. It does not make the system a production provider integration.

The normal candidate report endpoint remains review-support only and does not
use live transport for `real_provider_v1`. Live transport is only reachable
through the explicit smoke endpoint and only when all readiness gates pass.

## API

```text
GET  /api/provider/status
POST /api/events/{event_id}/provider-smoke-test
```

`GET /api/provider/status` now separates:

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

The endpoint reports only presence booleans and reason codes. It never returns
API keys, authorization headers, raw prompts, or raw provider responses.

`POST /api/events/{event_id}/provider-smoke-test` creates a draft candidate
report for one event. If any gate is missing, it records a sanitized provider
audit row and uses deterministic fallback when fallback is configured.

## Failure Reason Codes

The smoke path distinguishes:

```text
missing_secret
missing_base_url
missing_model
manual_live_smoke_disabled
provider_timeout
provider_invalid_response
provider_unavailable
```

The normal candidate endpoint records `manual_live_smoke_disabled` with
`manual live smoke endpoint was not used` when `real_provider_v1` is configured
but the operator did not call the explicit smoke endpoint.

## Safety Boundary

Phase 2.5 still does not:

```text
Connect to real CNC/PLC/SCADA.
Automatically stop machines.
Automatically modify machining parameters.
Connect OPC-UA/MQTT.
Connect MES/ERP/CMMS.
Add complex work orders or complex permissions.
Introduce LangGraph.
Let LLM/Agent output participate in deterministic anomaly detection.
Let LLM/Agent output participate in final safety review.
Persist raw prompts, raw responses, API keys, Authorization headers, or secrets.
```

Provider output can only create `draft` candidate review-support material.

## Manual Smoke Configuration

The allowed secret sources are:

```text
INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY
DEEPSEEK_API_KEY
```

The explicit smoke endpoint still requires:

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=real_provider_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=true
INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_VENDOR=deepseek_anthropic
INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL=deepseek-v4-pro[1m]
INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL=https://api.deepseek.com/anthropic
INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED=true
```

Do not write real API keys into the repository, documentation, test fixtures, or
terminal transcripts intended for archival.
