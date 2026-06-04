# Phase 2.2 Audit Visibility And Readiness Hardening

Date: 2026-06-01

## Goal

Expose provider readiness and provider-run audit metadata so engineers can see
whether candidate drafts came from deterministic local generation, fake provider
success, disabled fallback, or failed fallback.

Phase 2.2 still uses fake providers only. It does not add real provider
adapters, provider SDKs, API keys, credentials, or network model calls.

## Added API

```text
GET /api/provider/status
GET /api/events/{event_id}/provider-runs
GET /api/candidate-reports/{candidate_report_id}/provider-run
```

`GET /api/provider/status` returns current provider gate metadata:

```text
configured_provider
live_provider_enabled
fallback_provider
timeout_seconds
supported_fake_providers
real_provider_adapters_available
network_model_calls_enabled
```

`real_provider_adapters_available` and `network_model_calls_enabled` remain
`false` in Phase 2.2.

Provider audit endpoints return sanitized rows from `candidate_provider_runs`.
They expose fingerprints and status metadata, not raw requests, raw responses,
API keys, authorization headers, or secrets.

## Frontend Behavior

The Candidate tab now shows:

- provider readiness,
- event-scoped provider audit runs,
- provider/fallback metadata on candidate drafts.

This is provenance and audit context only. It does not alter candidate review
actions, review state, case status, feedback, deterministic anomaly detection,
or final safety review.

## Verification

Required checks:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected:

```text
pytest passes
node --check exits 0
fixture feedback SHA256 remains unchanged
```
