# Phase 3.2.3 Provider Operations Policy

Date: 2026-06-02

## Purpose

Phase 3.2.3 records provider operations policy for the governance decision
pack. It is documentation and governance only. It does not add provider
capability, provider execution paths, API behavior, frontend behavior,
industrial connectors, retries, work-order behavior, permission systems, or
production-control behavior.

## Execution Path Policy

For Phase 3.2, manual smoke remains the only real-provider execution path.

Operational rules:

- normal candidate generation remains separated from live provider transport,
- manual smoke remains explicit and operator-controlled,
- manual smoke remains outside default verification,
- no background provider calls are allowed,
- no provider execution path is added.

No provider execution path is added.

## Retry Policy

For Phase 3.2, retries remain absent.

Phase 3.2 may ask retry questions, but it does not approve or implement retry,
timeout backoff, queueing, background retry, or production rate-limit behavior.

## Rate-Limit Policy

The current per-event manual smoke limit remains the only documented smoke
limit. It is not a production rate limiter, work-order policy, permission
system, or plant-control safeguard.

Any broader provider rate-limit policy requires an explicit approval record.

## Operator-Facing Remediation Guidance

The following list is operator-facing remediation guidance.

Failure codes are operator-facing remediation guidance only:

```text
missing_secret: configure the provider API key outside the repository.
missing_base_url: configure the approved provider base URL.
missing_model: configure the approved provider model.
manual_live_smoke_disabled: enable the explicit manual smoke gate for an operator-approved smoke window.
provider_timeout: record sanitized audit metadata and use deterministic fallback for review-support continuity.
provider_invalid_response: record sanitized audit metadata and do not treat the provider output as usable.
provider_unavailable: record sanitized audit metadata and use deterministic fallback for review-support continuity.
provider_error: record sanitized audit metadata and classify the failure before any later approval.
```

These codes do not trigger automatic shutdown, machining-parameter changes,
work orders, external plant-system actions, final safety review, or
deterministic anomaly detection changes.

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
