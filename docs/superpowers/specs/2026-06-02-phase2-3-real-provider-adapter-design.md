# Phase 2.3 Real Provider Adapter Design

Date: 2026-06-02

## Goal

Design the future real provider adapter boundary without implementing a real
adapter, adding provider SDKs, configuring API keys, or making network model
calls.

Phase 2.3 is a design-only phase. It prepares the safety, configuration,
retention, failure, and audit rules that must be approved before Phase 2.4 can
implement one real provider adapter.

## Current Baseline

Phase 2.1 implemented the fake-provider boundary:

- provider interface,
- configuration parser,
- fake success and fake failure providers,
- output validation gates,
- SQLite `candidate_provider_runs`,
- deterministic fallback,
- live-disabled no-call tests.

Phase 2.2 exposed fake-provider readiness and sanitized audit visibility:

- `GET /api/provider/status`,
- `GET /api/events/{event_id}/provider-runs`,
- `GET /api/candidate-reports/{candidate_report_id}/provider-run`,
- Candidate tab provider readiness and audit display.

## Non-Negotiable Boundaries

The future real adapter must not:

- connect to real CNC/PLC/SCADA,
- perform automatic shutdown,
- automatically change machining parameters,
- connect OPC-UA/MQTT,
- connect MES/ERP/CMMS,
- add complex work orders or complex permissions,
- introduce LangGraph,
- participate in deterministic anomaly detection,
- participate in final safety review,
- create anything except `draft` candidate review-support material.

Provider output remains advisory draft material. Engineer review remains
required.

## Recommended Approach

Use one real provider adapter behind the existing `CandidateReportProvider`
protocol only after explicit approval.

The adapter should be selected by configuration, default disabled, and share the
same validation, fallback, and audit path used by fake providers. The service
layer remains responsible for:

- building the provider request from frozen fixture/runtime review context,
- invoking the selected provider only when live mode is enabled,
- validating provider output before persistence,
- creating a `draft` candidate report,
- recording `candidate_provider_runs`,
- making fallback visible.

The adapter should not own persistence, review-state transitions, case updates,
feedback, final safety review, or equipment-control behavior.

## Alternatives Considered

### Option A: Single Approved Adapter Behind Existing Boundary

Add one adapter such as `real_provider_v1` behind the existing provider
interface.

Tradeoff: narrowest implementation surface and easiest to test. It delays
multi-provider comparison.

Recommendation: use this option.

### Option B: Multi-Provider Router

Add a router for several provider vendors at once.

Tradeoff: flexible, but it expands configuration, failure cases, test matrix,
secret handling, and compliance surface before the first real adapter has been
proven.

Recommendation: do not use in Phase 2.4.

### Option C: Separate Live Endpoint

Add a separate endpoint such as:

```text
POST /api/events/{event_id}/candidate-report/live
```

Tradeoff: explicit, but duplicates candidate-generation behavior and can make
live generation look like a separate workflow rather than a gated provider
choice.

Recommendation: keep the existing candidate endpoint.

## Secret Handling

Secrets must stay outside the repository.

Allowed sources:

- process environment variables set by the local operator,
- a local secret manager configured outside this project directory,
- a deployment secret mechanism in a later deployment environment.

Disallowed:

- checked-in `.env` files,
- hardcoded API keys,
- secrets in docs,
- secrets in fixtures,
- secrets in SQLite,
- secrets in frontend responses,
- secrets in logs,
- secrets in test snapshots.

Suggested future environment variables:

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=real_provider_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=true
INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL=<operator supplied>
INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL=<operator supplied>
INDUSTRIAL_PHASE2_LIVE_PROVIDER_TIMEOUT_SECONDS=30
INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY=<operator supplied outside repo>
```

`GET /api/provider/status` must never return API keys, authorization headers,
or secret-derived values.

## Prompt And Response Retention

Default retention policy:

```text
Do not persist raw prompts or raw provider responses.
```

Continue persisting only sanitized audit metadata:

- request fingerprint,
- response fingerprint,
- provider name,
- model name,
- prompt template version,
- duration,
- status,
- fallback metadata,
- error code.

If prompt/response capture is ever needed, it must be a separate explicit debug
mode with all of these constraints:

- default off,
- local-only,
- clear warning in docs and UI/operator notes,
- redaction before persistence,
- retention duration documented,
- no secrets or authorization headers,
- no automatic upload,
- not enabled in tests by default.

Phase 2.4 should not enable raw prompt/response persistence unless it has a
separate approval.

## Redaction Rules

Before a request is sent to a real provider, the adapter boundary should build
a minimal payload from already-approved review context:

- event summary,
- source report summary,
- allowed evidence summaries,
- deterministic similar-case summaries,
- safety boundary text,
- prompt/template version.

It should exclude:

- API keys,
- local file system paths unless needed for evidence labels,
- operator usernames,
- machine credentials,
- network addresses,
- raw high-volume timeseries rows unless explicitly approved,
- any field not required for draft candidate generation.

Before audit metadata is persisted, ensure raw request/response text is not
stored. Fingerprints should be computed from the sanitized request/result shape.

## Timeout, Retry, And Rate Limit Policy

Suggested defaults:

```text
timeout_seconds = 30
max_attempts = 1
retry_enabled = false
rate_limit_policy = operator managed
```

Rationale:

- This is an engineer review-support feature, not a production-control loop.
- Long or repeated provider calls should not block the local review workflow.
- Deterministic fallback is safer than hidden retry complexity at this stage.

If retries are later approved, they should be limited to transient provider
transport failures and must not retry validation failures or safety-boundary
violations.

## Failure Taxonomy

The adapter should normalize failures into a small stable taxonomy:

```text
live_disabled
missing_secret
misconfigured_provider
provider_timeout
provider_rate_limited
provider_transport_error
provider_auth_error
provider_invalid_response
provider_validation_failed
provider_not_found
unknown_provider_error
```

Fallback behavior:

- If fallback is `deterministic_local_v1`, create a deterministic draft with
  `provider_status = failed_fallback` or `disabled_fallback`.
- If fallback is disabled, return `503` and create no candidate report.
- In both cases, write a provider audit row.

Failure must not alter review state, case status, feedback, fixtures, final
safety review, or equipment-control behavior.

## Audit Requirements

Continue using `candidate_provider_runs`.

Minimum fields for the first real adapter:

```text
provider_run_id
candidate_report_id
event_id
provider_mode
provider_name
model_name
prompt_template_version
status
fallback_used
fallback_reason
duration_ms
request_fingerprint
response_fingerprint
error_code
created_at
```

Do not add raw prompt/response columns in Phase 2.4 unless separately approved.

## Validation Requirements

Real provider output must pass the same validation gates as fake providers:

- non-empty title,
- non-empty summary,
- evidence references subset of the current event whitelist,
- bounded title length,
- bounded list sizes,
- mandatory safety note appended when absent.

Validation failure is a provider failure. It must follow the configured fallback
policy and remain visible in audit metadata.

## Frontend And API Wording

Frontend wording must continue to show provider provenance without implying
diagnosis authority or safety approval.

Acceptable wording:

```text
Provider readiness
Provider audit
Fallback used
Candidate draft
Engineer review required
```

Avoid wording such as:

```text
Final diagnosis
Safety approved
Autonomous decision
Control recommendation
Production action
```

## Testing Requirements For Phase 2.4

Before any real provider adapter is considered complete:

- disabled live mode proves no network-capable adapter is called,
- missing secret fails closed and uses deterministic fallback when configured,
- fake provider success/failure tests still pass,
- real adapter is tested through a mocked local transport, not a live external
  service,
- provider timeout maps to `provider_timeout`,
- invalid response maps to `provider_invalid_response` or
  `provider_validation_failed`,
- fallback-disabled failure returns `503` and creates no candidate report,
- audit rows contain fingerprints and no raw secrets,
- `pytest -q` passes,
- `node --check backend/app/static/app.js` passes,
- fixture feedback hash remains unchanged.

Live external smoke tests, if ever needed, should be manual and excluded from
the default test suite.

## Phase 2.4 Entry Gate

Do not start Phase 2.4 implementation until all of the following are approved:

- exact provider name,
- model name,
- allowed secret source,
- base URL policy,
- timeout value,
- retry policy,
- rate-limit expectation,
- prompt/response retention decision,
- redaction checklist,
- fallback policy,
- acceptance tests,
- manual live-smoke-test policy, if any.

## Phase 2.3 Acceptance Criteria

This design phase is complete when:

- real provider adapter implementation remains out of scope,
- no provider SDK, API key, or network model call is added,
- safety boundaries are explicit,
- secret handling is outside the repository,
- retention and redaction defaults are conservative,
- failure taxonomy is documented,
- Phase 2.4 entry gate is clear.
