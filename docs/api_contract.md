# API Contract

Base URL:

```text
http://127.0.0.1:8076
```

## Health

```text
GET /health
```

## Snapshot

```text
GET /api/snapshot
```

返回应用名称、fixture id、安全边界、事件摘要和 LLM trace。

## Events

```text
GET /api/events
GET /api/events/{event_id}
```

`GET /api/events` 返回事件摘要列表。  
`GET /api/events/{event_id}` 返回单事件详情和特征。

## Timeseries

```text
GET /api/timeseries
```

返回长时序曲线数据，按 timestamp 聚合多传感器值。

## Reports

```text
GET /api/events/{event_id}/report
GET /api/events/{event_id}/report-file/md
GET /api/events/{event_id}/report-file/json
```

`report` 返回结构化报告 DTO。  
`report-file` 用于下载 frozen report 文件。

## Evidence

```text
GET /api/events/{event_id}/evidence
```

返回当前事件的证据链 DTO。

## Agent Findings

```text
GET /api/events/{event_id}/agent-findings
```

返回当前事件的 Agent 分析链 DTO。

## Feedback

```text
GET  /api/feedback?event_id=...
POST /api/feedback
```

反馈状态：

```text
unreviewed
viewed
needs_more_evidence
confirmed
rejected
```

反馈保存到：

```text
fixtures/current_snapshot/feedback/interactive_feedback_records.json
```

## Review State

Round7 runtime review data is stored in SQLite:

```text
data/review_state.db
```

Fixtures under `fixtures/current_snapshot/` are read-only runtime inputs.

```text
GET  /api/review-state
GET  /api/review-state?status=unreviewed
GET  /api/review-state/{event_id}
POST /api/events/{event_id}/review-actions
GET  /api/events/{event_id}/timeline
```

Review states:

```text
unreviewed
viewed
needs_more_evidence
confirmed
rejected
archived
```

Supported review actions:

```text
mark_viewed -> viewed
request_more_evidence -> needs_more_evidence
confirm_assessment -> confirmed
reject_assessment -> rejected
archive_event -> archived
reopen_review -> viewed
```

Allowed transitions:

```text
unreviewed -> viewed
viewed -> needs_more_evidence
viewed -> confirmed
viewed -> rejected
needs_more_evidence -> viewed
needs_more_evidence -> confirmed
needs_more_evidence -> rejected
confirmed -> archived
confirmed -> viewed
rejected -> archived
rejected -> viewed
archived -> viewed
```

`reopen_review` is a manual correction action. It is only legal from
`confirmed`, `rejected`, or `archived`; it appends a `review_reopened` timeline
event and does not rerun diagnosis or call an LLM.

`POST /api/feedback` now saves feedback to SQLite and appends a `feedback_submitted`
timeline event. It does not implicitly change the review state; state changes must
go through `POST /api/events/{event_id}/review-actions`.

## Case Base

Runtime case entries are stored in:

```text
data/review_state.db
```

```text
GET  /api/cases
GET  /api/cases/{case_id}
POST /api/events/{event_id}/case-draft
PATCH /api/cases/{case_id}
```

Case statuses:

```text
draft
active
archived
```

Case drafts are generated deterministically from frozen fixture event/report data plus
SQLite review state and engineer feedback. Case entries are review-support artifacts
only: they do not connect to equipment, issue work orders, or control CNC/PLC/SCADA.

`PATCH /api/cases/{case_id}` edits human-owned fields:

```text
title
confirmed_cause
final_action
applicability_notes
case_status
```

## Similar Cases

```text
GET /api/events/{event_id}/similar-cases
```

Returns deterministic, read-only similar case matches for the selected event from
the existing SQLite `case_base_entries` table. The response excludes cases whose
`source_event_id` is the selected event.

Response item fields:

```text
case_id
source_event_id
title
anomaly_type
machine_id
component_id
case_status
score
match_reasons
confirmed_cause
final_action
updated_at
```

Scoring is explainable and deterministic:

```text
+50 same anomaly_type
+20 same component_id
+10 same machine_id
+10 active case_status
```

The endpoint returns `404` for unknown events and an empty list when there are no
matching case entries. It does not call an LLM, create embeddings, connect to a
vector database, or control CNC/PLC/SCADA equipment.

## Candidate Reports

```text
GET  /api/events/{event_id}/candidate-reports
POST /api/events/{event_id}/candidate-report
PATCH /api/candidate-reports/{candidate_report_id}
GET  /api/candidate-reports/{candidate_report_id}/markdown
```

Candidate reports are stored in the SQLite runtime database:

```text
data/review_state.db
```

Response fields:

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
quality_usefulness
evidence_alignment
missing_or_wrong_points
engineer_notes
reviewed_at
export_records
```

Candidate report statuses:

```text
draft
reviewed
rejected
```

The default generator is `deterministic_local_v1`. It is local and deterministic:
it reads the frozen event/report/evidence plus existing SQLite similar cases and
creates a draft for engineer review. It does not call a live LLM or external
model API.

`POST /api/events/{event_id}/candidate-report` appends a
`candidate_report_generated` timeline event. Candidate reports are marked as
`draft` by default, are review-support material only, and do not replace the
frozen report or final engineer safety review.

`PATCH /api/candidate-reports/{candidate_report_id}` accepts:

```json
{
  "candidate_status": "reviewed",
  "quality_usefulness": "useful",
  "evidence_alignment": "aligned",
  "missing_or_wrong_points": "No missing evidence found.",
  "engineer_notes": "Ready for handoff review."
}
```

Allowed candidate status transitions:

```text
draft -> reviewed
draft -> rejected
```

The endpoint appends `candidate_report_reviewed` or
`candidate_report_rejected` to the event timeline. It returns `404` for unknown
candidate reports and `400` for illegal transitions, such as changing a reviewed
candidate to rejected.

Phase 2.8 adds engineer-owned quality review metadata to candidate status
updates. These fields are candidate-review notes only. They do not change event
review state, deterministic anomaly detection, case status, or final safety
review.

The event-scoped list and create endpoints return `404` for unknown events.
Candidate update and Markdown export return `404` for unknown candidate reports.
These endpoints do not write to `fixtures/current_snapshot/` or control
CNC/PLC/SCADA equipment.

`GET /api/candidate-reports/{candidate_report_id}/markdown` returns a read-only
Markdown attachment for an existing candidate report. The export is formatted
from SQLite runtime state at request time and includes candidate metadata,
summary, evidence references, missing information, safety notes, and engineer
candidate-review metadata. It returns `404` for unknown candidate reports and
does not write to fixtures, the timeline, or external systems.

Phase 2.8 records a sanitized runtime export summary in SQLite:

```text
candidate_export_records
```

Export record fields:

```text
export_id
candidate_report_id
event_id
export_format
export_scope
sanitized
exported_at
```

The export record stores metadata only. It does not store Markdown content, raw
provider prompts, raw provider responses, API keys, Authorization headers, or
secrets.

## Live Provider Boundary Status

Round15 and round16 define the live provider boundary and implementation plan,
but the MVP does not implement a real live provider adapter.

Current runtime behavior remains:

```text
generator_name = deterministic_local_v1
candidate_status = draft
```

The existing candidate report endpoint remains the stable entry point:

```text
POST /api/events/{event_id}/candidate-report
```

Future Phase 2 provider metadata may be added as nullable response fields:

```text
provider_mode
provider_status
fallback_used
provider_audit_id
```

These fields are not required for current MVP clients. Any future provider path
must be explicitly enabled, default off, audited, validated, and limited to
draft candidate review material. Real provider adapters, credentials, network
calls, prompt/response retention policy, and provider-specific failure handling
are outside MVP scope.

## Phase 2.1 Fake Provider Boundary

Phase 2.1 implements fake-provider-only provider metadata on candidate reports.
The stable endpoint remains:

```text
POST /api/events/{event_id}/candidate-report
```

Additive response fields:

```text
provider_mode
provider_status
fallback_used
provider_audit_id
```

Supported provider names in Phase 2.1:

```text
deterministic_local_v1
fake_success_v1
fake_failure_v1
```

Runtime provider audit rows are stored in SQLite:

```text
candidate_provider_runs
```

Real live-provider adapters remain out of scope for Phase 2.1. This stage must
not add provider SDKs, API keys, credentials, real network model calls, or raw
prompt/response persistence. Provider output can only create `draft` candidate
review-support material.

## Phase 2.2 Provider Readiness And Audit

```text
GET /api/provider/status
GET /api/events/{event_id}/provider-runs
GET /api/candidate-reports/{candidate_report_id}/provider-run
POST /api/events/{event_id}/provider-smoke-test
GET /api/events/{event_id}/provider-runs/markdown
```

Provider status fields:

```text
configured_provider
live_provider_enabled
fallback_provider
timeout_seconds
supported_fake_providers
real_provider_adapters_available
network_model_calls_enabled
adapter_available
live_mode_enabled
secret_present
base_url_present
model_present
manual_smoke_flag_enabled
network_call_allowed
readiness_blockers
```

In Phase 2.4, `real_provider_adapters_available=true` only when
`configured_provider=real_provider_v1`. `network_model_calls_enabled` remains
`false` by default, even with live mode enabled, unless the operator also sets
the separate manual smoke-test flag.

In Phase 2.5, `network_call_allowed=true` means all of these are true:

```text
configured_provider=real_provider_v1
live_mode_enabled=true
secret_present=true
base_url_present=true
model_present=true
manual_smoke_flag_enabled=true
```

`readiness_blockers` may include:

```text
missing_secret
missing_base_url
missing_model
manual_live_smoke_disabled
provider_unavailable
```

Provider audit response fields:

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
trigger_source
created_at
```

Audit endpoints return sanitized metadata only. They do not return raw provider
requests, raw provider responses, API keys, authorization headers, or secrets.

Phase 2.7 adds optional filters to the event-scoped provider audit endpoint:

```text
GET /api/events/{event_id}/provider-runs?status=failed_fallback
GET /api/events/{event_id}/provider-runs?error_code=provider_error
GET /api/events/{event_id}/provider-runs?provider_name=fake_failure_v1
GET /api/events/{event_id}/provider-runs?limit=3
```

`limit` returns the most recent matching audit rows and is clamped to `1..100`.

Sanitized Markdown export uses the same filters:

```text
GET /api/events/{event_id}/provider-runs/markdown
GET /api/events/{event_id}/provider-runs/markdown?error_code=provider_error
```

The export returns `text/markdown; charset=utf-8` with attachment disposition.
It includes provider audit metadata and fingerprints only.

Phase 2.4 adds `real_provider_v1` for the approved DeepSeek
Anthropic-compatible provider boundary. The adapter accepts:

```text
INDUSTRIAL_PHASE2_LIVE_PROVIDER_VENDOR=deepseek_anthropic
INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL=deepseek-v4-pro[1m]
INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL=https://api.deepseek.com/anthropic
INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY=<set outside repo>
```

`DEEPSEEK_API_KEY` is also accepted for PoC compatibility. Candidate report
provider output can only create `draft` review-support material and still flows
through validation gates before persistence.

Phase 2.5 keeps normal candidate generation separated from manual live smoke:

```text
POST /api/events/{event_id}/candidate-report
```

does not call `real_provider_v1` live transport. If real provider mode is
configured there, it records `manual_live_smoke_disabled` and uses deterministic
fallback when fallback is configured.

The explicit manual smoke endpoint is:

```text
POST /api/events/{event_id}/provider-smoke-test
```

It creates a single draft candidate report for the selected event. It returns
`404` for unknown events. Phase 2.9 limits explicit manual smoke to one attempt
per event in the current runtime SQLite database; repeated smoke requests return
`429` before provider transport is called. Smoke failures are audited with
sanitized reason codes such as `missing_secret`, `missing_base_url`, `missing_model`,
`manual_live_smoke_disabled`, `provider_timeout`,
`provider_invalid_response`, or `provider_unavailable`.

Phase 2.9 adds provider audit source metadata:

```text
trigger_source=candidate_report
trigger_source=manual_smoke
```

Normal candidate fallback audit rows do not consume the manual smoke limit.
Phase 2.9 does not add automatic retries.

Provider status and audit responses do not return raw provider requests, raw
provider responses, API keys, authorization headers, or secrets.

## Phase 2.6 Manual Smoke Operator UI

The Candidate tab consumes `GET /api/provider/status` and displays readiness
fields as operator-visible status pills. The `Manual smoke` button is enabled
only when `network_call_allowed=true`.

Before calling `POST /api/events/{event_id}/provider-smoke-test`, the UI asks
for operator confirmation that the action creates one draft candidate report
only, does not control equipment, and does not store raw prompts, raw responses,
API keys, or Authorization headers.

This UI does not add a new API surface and does not change the normal candidate
generation endpoint.

## Phase 2.7 Provider Audit Filters

The Candidate tab exposes provider audit filters for `status`, `error_code`,
`provider_name`, and recent-row `limit`. It also provides a Markdown export link
for the selected event and current filters.

Failure labels are display-only helpers derived from sanitized `status` and
`error_code`; they do not trigger provider calls or change candidate reports.

## Phase 2.8 Candidate Review Loop And Export Audit

The Candidate tab exposes quality review controls for draft candidates:

```text
quality_usefulness
evidence_alignment
missing_or_wrong_points
engineer_notes
```

The same tab displays candidate export summaries from `export_records`.
Candidate quality review and export audit summaries are human-review metadata
only; they do not trigger provider calls or change event review state, case
state, deterministic anomaly detection, final safety review, or equipment
behavior.

## Phase 2.9 Manual Smoke Governance

Provider audit JSON and Markdown include `trigger_source`. The Candidate tab
shows this source for each provider audit row and displays the manual smoke
limit.

Repeated manual smoke requests for the same event return:

```text
429 Manual smoke limit reached for this event.
```

The limit is runtime-local and event-scoped. It applies only to explicit manual
smoke attempts through `POST /api/events/{event_id}/provider-smoke-test`.

## Phase 2.10 Final Handoff

Phase 2.10 adds no new API surface. The final provider runbook and delivery
package reference the API behavior already documented through Phase 2.9.

Current handoff documents:

```text
docs/phase2_10_final_handoff_and_delivery_package.md
docs/provider_runbook.md
docs/phase2_demo_script.md
docs/phase3_entry_questions.md
```

Phase 3 entry questions are planning input only and do not implement Phase 3.
