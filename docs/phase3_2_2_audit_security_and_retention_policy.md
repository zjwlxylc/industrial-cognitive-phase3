# Phase 3.2.2 Audit Security And Retention Policy

Date: 2026-06-02

## Purpose

Phase 3.2.2 defines audit security and retention policy for provider-related
readiness evidence. It is documentation and governance only. It does not add
storage behavior, provider capability, provider execution paths, API behavior,
frontend behavior, industrial connectors, or production-control behavior.

## Sanitized Audit Boundary

Provider audit and release evidence must remain metadata/fingerprint-only.

The runtime and exports must not persist or expose:

```text
raw prompts
raw responses
API keys
Authorization headers
secrets
```

This boundary applies to provider audit rows, candidate export audit records,
release evidence packages, demo notes, and operations runbooks.

## Retention Window

Phase 3.2 proposes the following retention window as a governance decision, not
as an implementation change:

```text
sanitized_provider_audit_metadata=90 days for demo/readiness review
release_readiness_evidence=retain with the release tag or commit
manual_smoke_evidence=retain only sanitized operator, event, outcome, and audit references
raw_provider_material=do not retain
```

Any different retention window requires a written approval record.

## Evidence To Retain

Release and operations evidence should include:

- `pytest -q` result.
- `node --check backend\app\static\app.js` result.
- fixture hash result.
- sensitive-information scan result.
- default provider status posture.
- rollback target.
- sanitized provider audit references when manual smoke is intentionally run.

## Evidence Not To Retain

- Raw provider prompts.
- Raw provider responses.
- API keys.
- Authorization headers.
- Secrets.
- Unsanitized request or response bodies.

## Security Review Questions

- Does any document imply raw prompt or raw response retention?
- Does any export include content beyond metadata/fingerprint-only fields?
- Does default verification still avoid real provider calls?
- Does the sensitive-information scan include key, Bearer token, and
  Authorization header patterns?
- Is the rollback target documented?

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
