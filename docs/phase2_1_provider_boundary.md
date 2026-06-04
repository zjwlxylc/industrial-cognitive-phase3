# Phase 2.1 Fake Provider Boundary

Date: 2026-06-01

## Positioning

Phase 2 is a provider-gated cognitive assistant prototype. Phase 2.1 is the
fake-provider boundary implementation only.

This stage proves the shape of the provider boundary before any real provider
adapter exists. It keeps the deterministic local generator as the safe fallback
and allows only fake adapters in tests and demos:

- `fake_success_v1`
- `fake_failure_v1`

## Implemented Boundary

The boundary lives in:

```text
backend/app/services/candidate_provider.py
```

It defines:

- `CandidateReportProvider` protocol,
- `CandidateProviderRequest`,
- `CandidateProviderResult`,
- `CandidateProviderConfig`,
- fake success and fake failure providers,
- output validation,
- SHA-256 fingerprints for audit metadata.

Provider output is validated before persistence. Validation requires non-empty
title and summary, removes evidence IDs outside the current event whitelist,
trims list sizes, and appends the mandatory safety note when missing.

## Audit Table

Provider attempts are stored in SQLite runtime state:

```text
candidate_provider_runs
```

Audit rows store status, fallback metadata, duration, fingerprints, and error
codes. They do not store raw secrets, API keys, authorization headers, prompts,
or full provider responses.

## Fallback Behavior

Default generation remains deterministic:

```text
provider_mode = deterministic
provider_status = not_requested
fallback_used = false
```

If a fake provider is configured while live mode is disabled, the fake provider
adapter is not called. The service records `disabled_fallback` and creates the
candidate with `deterministic_local_v1`.

If a fake provider fails and fallback is configured, the service records
`failed_fallback` and creates a deterministic draft. If fallback is disabled,
the API returns `503` and creates no candidate report.

## Out Of Scope

Real live-provider adapters remain out of scope for Phase 2.1. Do not add real
model SDKs, API keys, credential docs, network model calls, prompt/response
retention, or provider-specific compliance behavior in this stage. Those are
future Phase 2.x decisions.

The safety boundary remains unchanged:

- no real CNC/PLC/SCADA integration,
- no automatic shutdown,
- no automatic machining-parameter changes,
- no OPC-UA/MQTT,
- no MES/ERP/CMMS,
- no complex work orders or complex permissions,
- no LangGraph,
- no LLM/Agent participation in deterministic anomaly detection,
- no LLM/Agent participation in final safety review.

Provider output can only create draft candidate review-support material.

## Verification

Required Phase 2.1 checks:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```
