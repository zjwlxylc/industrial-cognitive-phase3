# Phase 3.1.2 Operations Runbook Closeout

Date: 2026-06-02

## Purpose

Phase 3.1.2 closes the operations runbook for the current readiness phase. It
does not add runtime behavior, provider capability, frontend behavior,
industrial connectors, retry logic, work-order behavior, permission systems, or
production-control behavior.

This document complements:

```text
docs/provider_runbook.md
docs/phase3_1_1_release_readiness_checklist.md
```

## Default startup

Use deterministic-local defaults unless a manual smoke operator explicitly sets
the approved live-provider environment for a one-event smoke run:

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=deterministic_local_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=false
INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
```

Default tests must not call a real provider. Manual real-provider smoke remains
outside default verification.

## Pre-demo checks

- Confirm the working tree is on the intended release or readiness branch.
- Confirm rollback target is `v0.2.0-phase2-complete`.
- Confirm the fixture feedback hash matches the Phase 3.1.1 checklist.
- Confirm `GET /api/provider/status` reports deterministic-local default
  posture when no live-provider environment is set.
- Confirm provider audit exports remain metadata/fingerprint-only.
- Confirm no API key, Bearer token, Authorization header, raw prompt, or raw
  provider response is stored in the repository or audit export.

## Manual smoke prerequisites

Manual smoke is optional, explicit, and operator-controlled. It is not required
for default release readiness.

Before any manual smoke:

- an operator must intentionally set the approved `real_provider_v1`
  environment variables outside the repository,
- `INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED` must be `true`,
- `GET /api/provider/status` must report `network_call_allowed=True`,
- the event id must be selected by the operator,
- the operator must accept that smoke creates one draft candidate only,
- the operator must confirm the result does not control equipment.

## Failure interpretation

Current failure codes are operational signals only:

```text
missing_secret
missing_base_url
missing_model
manual_live_smoke_disabled
provider_timeout
provider_invalid_response
provider_unavailable
provider_error
```

Interpretation rules:

- `missing_secret`, `missing_base_url`, and `missing_model` mean setup is
  incomplete.
- `manual_live_smoke_disabled` means the explicit manual smoke gate is closed.
- `provider_timeout`, `provider_invalid_response`, `provider_unavailable`, and
  `provider_error` mean the operator should inspect sanitized audit metadata
  and use deterministic fallback for review-support continuity.
- None of these codes authorizes automatic shutdown, machining-parameter
  changes, external work orders, or plant-system actions.

## Rollback conditions

Rollback means returning to `v0.2.0-phase2-complete`.

Use rollback if:

- default verification fails and cannot be explained as environment setup,
- sensitive-information scan finds a real secret pattern,
- provider audit exports expose raw prompts, raw responses, API keys,
  Authorization headers, or secrets,
- documentation implies production provider integration or equipment control,
- manual smoke behavior is treated as default verification.

## Persistent Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Provider output remains draft candidate review-support material only.
