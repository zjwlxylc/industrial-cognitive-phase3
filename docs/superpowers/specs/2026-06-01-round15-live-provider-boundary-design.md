# Round15 Live Provider Boundary Design

## Goal

Design the boundary for an optional live LLM/provider path for candidate report
generation, without implementing provider calls in this round.

The live provider must remain a cognitive-support source for draft candidate
reports only. It must not participate in deterministic anomaly detection, final
safety review, review-state transitions, equipment control, or production-impact
actions.

## Assumptions

- The current deterministic generator, `deterministic_local_v1`, remains the
  default and must keep working without network access.
- Candidate reports remain SQLite runtime artifacts and are never written into
  `fixtures/current_snapshot/`.
- Any future live provider output enters the existing `candidate_status = draft`
  review workflow and must be marked `reviewed` or `rejected` by an engineer.
- This design does not connect to real CNC/PLC/SCADA, OPC-UA/MQTT,
  MES/ERP/CMMS, or any live provider.
- This design does not introduce LangGraph, complex permissions, work orders, or
  automatic machining-parameter changes.

## Recommended Approach

Use a provider boundary behind the existing candidate report generation service.
The existing API can remain:

```text
POST /api/events/{event_id}/candidate-report
```

Provider selection should be configuration-driven and default to local
deterministic generation. A future optional request field may ask for a provider,
but the service must ignore or reject live-provider requests unless live mode is
explicitly enabled in configuration.

This keeps the product behavior stable: users still generate a candidate report,
then review, reject, or export it. The provider becomes an implementation detail
with visible audit metadata, not a new decision-making workflow.

## Non-Negotiable Invariants

Any future implementation must preserve these invariants:

- Candidate creation always produces `candidate_status = draft`.
- Provider output must never change review state, case status, feedback, or
  timeline event types other than candidate-generation audit events.
- Provider-selected `evidence_refs` must be a subset of the evidence IDs already
  allowed for the selected frozen event.
- Mandatory safety notes must be present even when a provider omits them.
- If live provider execution fails and fallback is used, the response and audit
  metadata must make fallback visible. Fallback must not silently look like a
  successful live generation.
- With live mode disabled, tests must be able to prove that no network-capable
  provider path was called.

## Alternatives Considered

### Option A: Configuration-Only Provider Selection

The backend selects the provider using environment variables. The UI does not
offer a provider switch.

Tradeoff: simplest and safest for demos, but less flexible for comparing local
and live outputs.

### Option B: Explicit UI Provider Choice Behind a Disabled Gate

The UI can show provider mode only when the backend says live provider is
enabled. The default visible action remains local generation.

Tradeoff: better for later demonstrations, but it adds UI surface and test cases.

### Option C: Separate Live Candidate Endpoint

Add a separate endpoint such as:

```text
POST /api/events/{event_id}/candidate-report/live
```

Tradeoff: very explicit, but it duplicates the candidate generation path and can
make the live path feel like a special workflow rather than a provider choice.

Recommendation: start with Option A for implementation. Option B can be added
later if live/local side-by-side evaluation becomes important.

## Provider Boundary

Future provider code should implement one narrow interface:

```python
class CandidateReportProvider(Protocol):
    provider_name: str

    def generate(self, request: CandidateReportProviderRequest) -> CandidateReportProviderResult:
        ...
```

The request should contain only review-support context already available to the
MVP:

- event summary and feature data from the frozen fixture,
- frozen source report fields,
- evidence references and evidence summaries,
- deterministic similar-case summaries from SQLite,
- safety boundary text,
- prompt/template version if using a live LLM.

The result should be a draft candidate payload, not a persisted database row:

- title,
- summary,
- evidence references,
- missing information,
- safety notes,
- provider metadata,
- sanitized audit metadata.

The service layer remains responsible for validating the result, creating the
SQLite candidate report, and appending `candidate_report_generated`.

Provider output validation should happen before persistence:

- reject or remove evidence references outside the selected event's evidence
  whitelist,
- require non-empty title and summary,
- cap title and list sizes to keep the UI and Markdown export readable,
- append mandatory safety notes if missing,
- treat malformed provider output as provider failure and follow the configured
  fallback behavior.

## Configuration Draft

Future implementation should use explicit opt-in settings:

```text
INDUSTRIAL_MVP_CANDIDATE_PROVIDER=deterministic_local_v1
INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED=false
INDUSTRIAL_MVP_LIVE_PROVIDER_NAME=
INDUSTRIAL_MVP_LIVE_PROVIDER_MODEL=
INDUSTRIAL_MVP_LIVE_PROVIDER_BASE_URL=
INDUSTRIAL_MVP_LIVE_PROVIDER_TIMEOUT_SECONDS=30
INDUSTRIAL_MVP_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
```

Rules:

- `INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED=false` means no live provider code path
  may perform network calls.
- Missing provider credentials must fail closed and fall back to deterministic
  local generation if fallback is configured.
- Secrets must come from the environment or a local secret mechanism outside
  this repository. They must not be written to docs, fixtures, SQLite audit
  tables, logs, or frontend responses.

## API Contract Draft

Keep existing response fields and add provider metadata only after implementation:

```text
candidate_report_id
event_id
source_report_id
generator_name
title
summary
evidence_refs
missing_information
safety_notes
candidate_status
created_at
provider_mode
provider_status
fallback_used
provider_audit_id
```

These fields should be additive and nullable so existing candidate-report
clients remain compatible.

Suggested values:

```text
provider_mode: deterministic | live
provider_status: not_requested | succeeded | failed_fallback | disabled_fallback
fallback_used: true | false
```

The current `generator_name` should remain for backward compatibility. For local
generation it stays `deterministic_local_v1`. For live generation it may be the
provider adapter name, such as `live_llm_v1`, while `provider_audit_id` points to
audit details.

## Audit Design

A future implementation should add a SQLite runtime table such as
`candidate_provider_runs`.

Suggested fields:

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

`candidate_report_id` may be nullable while a provider run is being recorded. If
a candidate report is successfully created, the run should be updated with the
created candidate ID. If generation fails without fallback and no candidate is
created, the audit row should still explain the failure.

Do not store raw secrets, API keys, authorization headers, or full provider
responses by default. If prompt/response capture is ever needed for debugging,
it should be a separate explicit debug setting and should still redact sensitive
fields.

## Failure Behavior

Live provider failure must not block the engineer review workflow.

Expected behavior:

1. If live provider is disabled, use deterministic local generation.
2. If live provider is enabled but misconfigured, use deterministic fallback and
   record `disabled_fallback` or `failed_fallback`.
3. If live provider times out or returns invalid JSON, use deterministic fallback
   and record the failure reason.
4. If fallback is disabled, return a clear `503` without creating a candidate
   report.

In all cases, failure must not alter review state, case base entries, fixture
files, or safety boundaries.

Fallback visibility is required. A generated candidate that came from fallback
must carry `fallback_used = true`, a non-empty fallback reason in audit metadata,
and UI-visible wording such as "Generated by deterministic fallback" rather than
appearing as a successful live-provider result.

## Frontend Behavior Draft

The Candidate tab should remain simple:

- show the provider/generator name on each candidate report,
- show whether fallback was used if that metadata exists,
- keep `Mark reviewed`, `Reject draft`, and `Download Markdown` unchanged,
- avoid any wording that implies the live provider is a final diagnosis or
  safety approval.

If a provider selector is later added, hide it unless the backend reports live
provider availability.

## Testing Strategy

Future implementation should be test-first:

- live disabled uses `deterministic_local_v1` and performs no network call,
- live enabled success creates a draft candidate with provider metadata,
- live timeout falls back deterministically and records audit metadata,
- invalid provider output is rejected and falls back,
- fallback disabled returns `503` and creates no candidate report,
- fixture feedback hash remains unchanged,
- `pytest -q` and `node --check backend\app\static\app.js` pass.

Tests should use fake provider adapters. They should not call real external
model APIs.

## Implementation Sequencing

The next implementation round should still avoid real provider calls:

1. Add the provider interface, configuration parser, fake provider adapter,
   audit table, validation gates, and deterministic fallback behavior.
2. Prove with tests that live disabled performs no network-capable call.
3. Prove with tests that fake-provider success and fake-provider failure create
   the expected candidate/audit/fallback behavior.
4. Only after that should a separate later round consider a real provider
   adapter, still default off and still outside deterministic anomaly detection
   or final safety review.

## Out Of Scope

Do not add in the live-provider implementation round:

- real CNC/PLC/SCADA integration,
- automatic shutdown,
- automatic machining-parameter changes,
- OPC-UA/MQTT,
- MES/ERP/CMMS,
- complex work orders,
- complex permissions,
- LangGraph,
- embeddings or vector databases,
- LLM participation in deterministic anomaly detection,
- LLM participation in final safety review,
- automatic review-state transitions based on provider output.

## Acceptance Criteria For This Design

This design is ready for implementation planning when reviewers agree that:

- live provider is explicitly opt-in and default off,
- deterministic local fallback remains the primary safe path,
- provider output can only create draft candidate review material,
- audit metadata is sufficient to explain live/fallback behavior,
- secrets and raw provider payloads are not persisted by default,
- safety boundaries remain unchanged.
