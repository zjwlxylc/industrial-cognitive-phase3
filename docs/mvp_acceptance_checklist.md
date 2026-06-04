# MVP Acceptance Checklist

Use this checklist before handing off or demonstrating the MVP.

## 1. Baseline Commands

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
```

Expected:

```text
pytest passes with 27 passed
node --check passes
```

## 2. Runtime Reset

Optional clean-start reset:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

Confirm:

```text
data/review_state.db is reset.
fixtures/current_snapshot/ remains unchanged.
```

## 3. API Checks

Start the app:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

Check:

```text
GET  /health
GET  /api/events
GET  /api/events/{event_id}/report
GET  /api/events/{event_id}/evidence
GET  /api/events/{event_id}/agent-findings
GET  /api/review-state/{event_id}
POST /api/events/{event_id}/review-actions
POST /api/feedback
POST /api/events/{event_id}/case-draft
PATCH /api/cases/{case_id}
GET  /api/events/{event_id}/similar-cases
GET  /api/events/{event_id}/candidate-reports
POST /api/events/{event_id}/candidate-report
PATCH /api/candidate-reports/{candidate_report_id}
GET  /api/candidate-reports/{candidate_report_id}/markdown
GET  /api/events/{event_id}/timeline
```

Expected:

```text
Review state transitions are persisted.
Feedback is saved to SQLite.
Case draft creation rejects duplicates with 409.
Case updates persist.
Similar cases return deterministic score and match_reasons.
Candidate report generation returns a draft with evidence_refs and safety_notes.
candidate_report_generated is recorded in timeline.
Candidate reports can be marked reviewed or rejected by an engineer.
candidate_report_reviewed and candidate_report_rejected are recorded in timeline.
Candidate reports can be exported as Markdown attachments without creating timeline events.
reopen_review records review_reopened in timeline.
```

## 4. Browser Checks

Open:

```text
http://127.0.0.1:8076
```

Check:

```text
Event list loads.
Timeseries chart renders.
Report, Evidence, Agent, Feedback, Cases, Timeline tabs load.
Review actions work.
Feedback can be submitted.
Case draft can be created.
Case base can be edited.
Similar cases are displayed read-only.
Candidate report tab can generate and display draft review material.
Candidate report tab can mark draft candidates reviewed or rejected.
Candidate report tab provides a Markdown download for generated candidates.
Reopen action appears only from confirmed, rejected, or archived states.
```

If CDP click or screenshot automation times out, use API verification to supplement the end-to-end path and record the browser automation limitation. Do not treat screenshot-tool timeout as a business failure by itself.

## 5. Fixture Non-Write Check

Before and after API/browser verification:

```powershell
Get-FileHash fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected:

```text
Hash does not change during review-state, feedback, case, similar-case, reopen, or reset workflows.
Hash does not change during candidate report generation.
Hash does not change during candidate report Markdown export.
Closeout baseline SHA256:
F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48
```

## 6. Safety Boundary

Confirm the MVP still does not include:

```text
Real CNC/PLC/SCADA integration.
Automatic shutdown.
Automatic machining-parameter changes.
OPC-UA/MQTT.
MES/ERP/CMMS.
Complex work orders.
Complex permissions.
LangGraph.
LLM participation in deterministic anomaly detection or final safety review.
Candidate reports replacing frozen reports or engineer review.
Embeddings or vector database for similar-case retrieval.
Real live-provider adapters during MVP.
```

## 7. MVP Closeout Boundary

Confirm:

```text
Round15 designed the live provider boundary.
Round16 wrote the fake-provider-first implementation plan only.
Round17 closes the MVP.
Real live-provider adapters are outside MVP scope and belong to Phase 2.
```

## 8. Phase 2.1 Acceptance

Confirm:

```text
Only fake provider adapters are implemented.
Live-disabled mode does not call fake provider adapters.
Fake provider success creates a draft candidate with audit metadata.
Fake provider failure uses deterministic fallback when configured.
Fallback-disabled fake provider failure returns 503 and creates no candidate.
candidate_provider_runs stores audit metadata without raw secrets or payloads.
Real live-provider adapters remain future Phase 2.x work, not Phase 2.1.
```

Required commands:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

## 9. Phase 2.2 Acceptance

Confirm:

```text
GET /api/provider/status reports fake-provider readiness.
GET /api/events/{event_id}/provider-runs returns sanitized audit rows.
GET /api/candidate-reports/{candidate_report_id}/provider-run returns the
candidate audit row when one exists.
Audit responses expose fingerprints, not raw prompts, raw responses, API keys,
authorization headers, or secrets.
Candidate tab shows provider readiness and event provider audit metadata.
Real live-provider adapters remain future Phase 2.x work.
```

## 10. Phase 2.4 Acceptance

Confirm:

```text
Approval record exists and is approved.
real_provider_v1 uses the approved DeepSeek Anthropic-compatible configuration.
API keys are read from environment variables only and are not checked in.
Live-disabled mode does not call the real-provider transport.
Missing secret, timeout, and invalid provider output fall back deterministically
when fallback is configured.
Successful mocked real-provider output creates only a draft candidate report.
Provider audit rows remain sanitized and fingerprint-only.
Default pytest verification makes no real network model call.
Manual live smoke testing remains separate from default tests.
```

## 11. Phase 2.5 Acceptance

Confirm:

```text
GET /api/provider/status reports adapter_available, live_mode_enabled,
secret_present, base_url_present, model_present, manual_smoke_flag_enabled,
network_call_allowed, and readiness_blockers.
Status responses expose only presence booleans and reason codes, not API keys.
POST /api/events/{event_id}/candidate-report does not call real_provider_v1
live transport.
POST /api/events/{event_id}/provider-smoke-test is the explicit single-event
manual smoke path.
Smoke failures record sanitized reason codes such as missing_secret,
missing_base_url, missing_model, manual_live_smoke_disabled, provider_timeout,
provider_invalid_response, and provider_unavailable.
Successful mocked smoke output creates only a draft candidate report.
Default pytest verification makes no real network model call.
Phase 2.5 is not production integration and does not expand external-system or
equipment-control scope.
```

## 12. Phase 2.6 Acceptance

Confirm:

```text
Candidate tab displays readiness pills for adapter_available, live_mode_enabled,
secret_present, base_url_present, model_present, manual_smoke_flag_enabled, and
network_call_allowed.
Candidate tab displays readiness_blockers.
Manual smoke button is disabled unless network_call_allowed=true.
Manual smoke button calls POST /api/events/{event_id}/provider-smoke-test only
after operator confirmation.
Operator confirmation states that smoke creates one draft candidate only, does
not control equipment, and does not store raw prompts, raw responses, API keys,
or Authorization headers.
Normal candidate generation remains separate from manual smoke.
Default pytest verification makes no real network model call.
Phase 2.6 is not production integration and does not expand external-system or
equipment-control scope.
```

## 13. Phase 2.7 Acceptance

Confirm:

```text
GET /api/events/{event_id}/provider-runs supports status, error_code,
provider_name, and limit filters.
limit returns recent audit rows and is clamped to 1..100.
GET /api/events/{event_id}/provider-runs/markdown exports sanitized Markdown.
Audit JSON and Markdown contain metadata and fingerprints only.
Audit JSON and Markdown do not contain raw prompts, raw responses, API keys,
Authorization headers, or secrets.
Candidate tab exposes provider audit filters and failure classification labels.
Candidate tab provides a sanitized audit Markdown download link for the selected
event and filters.
Default pytest verification makes no real network model call.
Phase 2.7 is not production integration and does not expand external-system or
equipment-control scope.
```

## 14. Phase 2.8 Acceptance

Confirm:

```text
PATCH /api/candidate-reports/{candidate_report_id} records engineer-owned
quality_usefulness, evidence_alignment, missing_or_wrong_points, engineer_notes,
and reviewed_at on legal draft -> reviewed/rejected transitions.
Illegal candidate status transitions remain rejected.
Candidate quality review does not change event review state, case status,
deterministic anomaly detection, final safety review, or equipment behavior.
GET /api/candidate-reports/{candidate_report_id}/markdown includes engineer
candidate review metadata.
Markdown export records sanitized candidate_export_records metadata only.
Export audit records do not store Markdown content, raw prompts, raw responses,
API keys, Authorization headers, or secrets.
Candidate tab exposes candidate quality review controls and export summaries.
Default pytest verification makes no real network model call.
Phase 2.8 is not production integration and does not expand external-system or
equipment-control scope.
```

## 15. Phase 2.9 Acceptance

Confirm:

```text
Provider audit rows expose trigger_source.
Normal candidate generation audit rows use trigger_source=candidate_report.
Explicit manual smoke audit rows use trigger_source=manual_smoke.
POST /api/events/{event_id}/provider-smoke-test allows one explicit manual
smoke attempt per event in the current runtime database.
A repeated manual smoke attempt for the same event returns 429 before provider
transport is called.
Normal candidate fallback audit rows do not consume the manual smoke limit.
Provider audit Markdown includes trigger_source and remains sanitized.
Candidate tab displays provider audit source and the manual smoke limit.
No automatic retry loop is introduced.
Default pytest verification makes no real network model call.
Phase 2.9 is not production integration and does not expand external-system or
equipment-control scope.
```

## 16. Phase 2.10 Acceptance

Confirm:

```text
docs/phase2_10_final_handoff_and_delivery_package.md exists.
docs/provider_runbook.md exists.
docs/phase2_demo_script.md exists.
docs/phase3_entry_questions.md exists.
README, API contract, roadmap, migration log, acceptance checklist, and safety
boundaries reference Phase 2.10.
pytest -q passes.
node --check backend\app\static\app.js passes.
Fixture feedback hash remains
F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48.
Sensitive-information scan finds no sk- shaped key, Bearer token, or real
Authorization header.
Default provider state remains deterministic_local_v1 with live provider and
network model calls disabled.
Phase 3 entry questions are planning input only.
Phase 2.10 is not production integration and does not expand external-system or
equipment-control scope.
```
