# Industrial Cognitive Phase 3

Provider-gated cognitive assistant prototype for industrial review-support
candidate reports.

## Standalone Phase 3 Package

This repository is the standalone Phase 3 public package:

```text
industrial-cognitive-phase3
```

It contains the Phase 2 delivery baseline plus the completed Phase 3
governance/readiness closeout and customer demonstration materials.

Historical records may mention `industrial-cognitive-phase2` and
`industrial-cognitive-system` because Phase 3.9 documented the original
workspace naming cleanup. The active standalone project name is now
`industrial-cognitive-phase3`.

The workspace started as the Phase 2 provider-boundary project, then continued
into Phase 3 release readiness, governance gate automation, drift detection,
release evidence snapshot automation, deferred-decision closeout, and final
handoff.

Treat this workspace as:

```text
Phase 2 delivery baseline + Phase 3 governance/readiness closeout
```

The Phase 3 records in this directory are intentional. They extend the Phase 2
delivery baseline with local governance and release-evidence work; they do not
add provider execution paths, API behavior, frontend behavior, industrial
connectors, retries, work-order behavior, permission systems, or
production-control behavior.

Phase 3.9 performed the workspace naming cleanup and records it in:

```text
docs/phase3_9_workspace_naming_cleanup.md
```

## Phase 2.1 Scope

Phase 2.1 implements the first provider boundary with fake providers only:

- provider interface,
- environment configuration parser,
- `fake_success_v1`,
- `fake_failure_v1`,
- SQLite `candidate_provider_runs` audit table,
- provider output validation gates,
- deterministic fallback,
- tests proving live-disabled mode does not call a provider adapter,
- static frontend display for provider/fallback metadata.

The copied MVP remains a reference baseline only. This project is independent
and should not write to `../industrial-cognitive-mvp`.

## Phase 2.2 Scope

Phase 2.2 adds audit visibility and readiness hardening while staying
fake-provider-only:

- `GET /api/provider/status`,
- `GET /api/events/{event_id}/provider-runs`,
- `GET /api/candidate-reports/{candidate_report_id}/provider-run`,
- Candidate tab provider readiness and event audit display.

These endpoints expose sanitized metadata and fingerprints only. They do not
store or return raw provider prompts, raw responses, API keys, authorization
headers, or secrets.

## Phase 2.3 Scope

Phase 2.3 is design-only. It documents the future real provider adapter boundary
without implementing a real adapter, adding provider SDKs, configuring API keys,
or making network model calls.

Design document:

```text
docs/superpowers/specs/2026-06-02-phase2-3-real-provider-adapter-design.md
```

## Phase 2.4 Scope

Phase 2.4 implements the first explicitly approved real provider adapter behind
the existing provider boundary. The implementation plan is saved at:

```text
docs/superpowers/plans/2026-06-02-phase2-4-first-real-provider-adapter.md
```

The approval record is saved at `docs/phase2_4_approval_record.md` with:

```text
approval_status: approved
```

The approved adapter is `real_provider_v1` for the PoC-derived
DeepSeek Anthropic-compatible configuration. It is still default-off for
automatic network model calls; tests use mocked transports and must not call a
real provider.

## Phase 2.5 Scope

Phase 2.5 adds manual live smoke readiness and a single-event explicit smoke
path:

- `GET /api/provider/status` now reports separate readiness booleans for adapter
  availability, live mode, secret presence, base URL, model, manual smoke flag,
  and network-call allowance.
- `POST /api/events/{event_id}/provider-smoke-test` is the only endpoint that
  can request a manual live smoke run.
- The normal candidate report endpoint does not call `real_provider_v1`
  transport; if real provider mode is configured there, it records
  `manual_live_smoke_disabled` and uses deterministic fallback when configured.
- Smoke output still creates only a `draft` candidate report.

Phase 2.5 is not production integration and does not expand the external-system
or equipment-control boundary.

## Phase 2.6 Scope

Phase 2.6 exposes Phase 2.5 readiness and manual smoke control in the Candidate
tab:

- readiness pills show adapter, live mode, secret presence, base URL, model,
  manual flag, network allowance, and blockers,
- `Manual smoke` is disabled unless `network_call_allowed=true`,
- the UI asks for operator confirmation before calling the smoke endpoint,
- the confirmation states that smoke only creates one draft candidate report,
  does not control equipment, and does not store raw prompts, raw responses,
  API keys, or Authorization headers.

The frontend uses the existing explicit endpoint:

```text
POST /api/events/{event_id}/provider-smoke-test
```

Phase 2.6 is still not production integration.

## Phase 2.7 Scope

Phase 2.7 improves provider audit query and failure analysis:

- `GET /api/events/{event_id}/provider-runs` supports `status`,
  `error_code`, `provider_name`, and `limit` query filters,
- `GET /api/events/{event_id}/provider-runs/markdown` exports sanitized audit
  metadata as a Markdown attachment,
- Candidate tab includes provider audit filters and short failure labels,
- audit export and JSON responses remain metadata/fingerprint only.

Phase 2.7 does not expose raw prompts, raw responses, API keys, Authorization
headers, or secrets. It is still not production integration.

## Phase 2.8 Scope

Phase 2.8 strengthens the human candidate review loop:

- candidate reports can record engineer-owned quality review fields,
- reviewed/rejected candidate updates can include usefulness, evidence
  alignment, missing or wrong points, and engineer notes,
- candidate Markdown downloads record sanitized export audit summaries,
- Candidate tab exposes compact quality review controls and export history.

Phase 2.8 does not change deterministic event review state, case status,
provider execution, final safety review, or equipment-control boundaries.

## Phase 2.9 Scope

Phase 2.9 hardens manual smoke governance and provider regression coverage:

- explicit manual smoke is limited to one attempt per event in the current
  runtime SQLite database,
- repeated manual smoke returns `429` before provider transport is called,
- provider audit rows expose `trigger_source` as `candidate_report` or
  `manual_smoke`,
- Candidate tab displays provider audit source and the manual smoke limit,
- regression docs cover readiness, smoke, fallback, audit query, audit export,
  and no-retry expectations.

Phase 2.9 does not add retries, production provider integration, or industrial
control behavior.

## Phase 2.10 Scope

Phase 2.10 closes the current Phase 2 delivery package:

- final handoff record in `docs/phase2_10_final_handoff_and_delivery_package.md`,
- provider runbook in `docs/provider_runbook.md`,
- local demo script in `docs/phase2_demo_script.md`,
- Phase 3 entry questions in `docs/phase3_entry_questions.md`,
- final verification record covering tests, static JavaScript check, fixture
  hash, sensitive-information scan, and default provider state.

Phase 2.10 does not add API behavior, provider execution paths, frontend
features, Phase 3 implementation, or industrial control behavior.

## Phase 3.1 Scope

Phase 3.1 starts release and operations readiness planning:

- readiness record in `docs/phase3_1_release_and_operations_readiness.md`,
- release checklist in `docs/phase3_1_1_release_readiness_checklist.md`,
- operations closeout in `docs/phase3_1_2_operations_runbook_closeout.md`,
- evidence package in
  `docs/phase3_1_3_release_candidate_evidence_package.md`,
- release baseline set to `v0.2.0-phase2-complete`,
- operations governance for default provider posture, manual smoke, audit
  evidence, rollback, and verification,
- no runtime, provider, frontend, industrial connector, retry, work-order, or
  permission capability added.

Phase 3.1 remains documentation and governance only. Default tests must not
call a real provider.

## Phase 3.2 Scope

Phase 3.2 is a governance decision pack:

- provider approval and ownership in
  `docs/phase3_2_1_provider_approval_and_ownership.md`,
- audit security and retention policy in
  `docs/phase3_2_2_audit_security_and_retention_policy.md`,
- provider operations policy in
  `docs/phase3_2_3_provider_operations_policy.md`,
- Phase 3 entry-question classification in
  `docs/phase3_2_entry_questions_resolution_matrix.md`.

Phase 3.2 does not approve provider expansion, industrial integration,
production provider operation, retries, work orders, complex permissions, API
behavior, frontend behavior, or equipment-control behavior.

## Phase 3.3 Scope

Phase 3.3 adds local governance gate automation:

- approval record template in `docs/phase3_3_1_approval_record_template.md`,
- reusable template in `docs/templates/phase3_approval_record_template.md`,
- local checker in `scripts/phase3_governance_gate_check.py`,
- approval record fixtures in `tests/fixtures/phase3_approval_records/`,
- handoff record in `docs/phase3_3_governance_gate_automation.md`.

Run the gate with:

```powershell
python scripts/phase3_governance_gate_check.py
```

The checker is a local governance check only. Passing it does not approve a real
provider, provider expansion, industrial-system connection, retry/background
provider call, API change, frontend feature, work order, complex permission
system, automatic shutdown, automatic machining-parameter change, or LangGraph.

## Phase 3.4 Scope

Phase 3.4 adds governance evidence and drift detection:

- evidence manifest guidance in
  `docs/phase3_4_1_governance_evidence_manifest.md`,
- reusable evidence template in
  `docs/templates/phase3_governance_evidence_manifest_template.md`,
- drift scan handoff in
  `docs/phase3_4_governance_evidence_and_drift_detection.md`,
- documentation drift fixtures in `tests/fixtures/phase3_governance_drift/`,
- `--scan-doc` and `--scan-docs` support in
  `scripts/phase3_governance_gate_check.py`.

Run documentation drift detection with:

```powershell
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
```

The evidence manifest and drift scan are local governance evidence only. They do
not approve provider expansion, industrial integration, retries, background
provider calls, API changes, frontend features, work orders, complex
permissions, automatic shutdown, automatic machining-parameter changes, or
LangGraph.

## Phase 3.5 Scope

Phase 3.5 adds local release evidence snapshot automation:

- snapshot schema in
  `docs/phase3_5_1_release_evidence_snapshot_schema.md`,
- reusable JSON template in
  `docs/templates/phase3_release_evidence_snapshot_template.json`,
- local snapshot generator in
  `scripts/phase3_release_evidence_snapshot.py`,
- handoff record in
  `docs/phase3_5_release_evidence_snapshot_automation.md`,
- snapshot fixtures in `tests/fixtures/phase3_release_evidence/`.

Generate a snapshot with:

```powershell
python scripts/phase3_release_evidence_snapshot.py
```

The snapshot records current gate/drift output, fixture hash, Git HEAD, working
tree status, and verification command references. It is evidence only and does
not approve provider expansion, industrial integration, retries, background
provider calls, API changes, frontend features, work orders, complex
permissions, automatic shutdown, automatic machining-parameter changes, or
LangGraph.

## Phase 3.6 Scope

Phase 3.6 closes the release evidence loop with a generated local snapshot and
a human-readable closeout record:

- closeout record in `docs/phase3_6_release_evidence_closeout.md`,
- generated snapshot artifact in `docs/phase3_6_release_evidence_snapshot.json`,
- regression tests in `tests/test_phase3_release_evidence_closeout.py`.

Phase 3.6 is evidence documentation only. It does not add provider capability,
provider execution paths, API behavior, frontend behavior, runtime database
behavior, retries, background provider calls, industrial connectors, work-order
behavior, permission systems, or production-control behavior.

## Phase 3.7 Scope

Phase 3.7 adds a deferred decisions register:

- register in `docs/phase3_7_deferred_decisions_register.md`,
- regression tests in `tests/test_phase3_deferred_decisions_register.py`,
- implementation plan in
  `docs/superpowers/plans/2026-06-03-phase3-7-deferred-decisions-register.md`.

The register classifies Phase 3 entry questions and Phase 3.2 matrix items as
answered, deferred, or `blocked_pending_approval`. Deferred decision does not
equal approval. Phase 3.7 adds no provider capability, provider execution path,
API behavior, frontend behavior, retry/background provider call, industrial
connector, work-order behavior, permission system, or production-control
behavior.

## Phase 3.8 Scope

Phase 3.8 adds the final Phase 3 handoff and workspace naming cleanup plan:

- final handoff in
  `docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md`,
- regression tests in `tests/test_phase3_final_handoff.py`,
- implementation plan in
  `docs/superpowers/plans/2026-06-03-phase3-8-final-handoff-and-workspace-naming-cleanup.md`.

Phase 3.8 closes Phase 3 as governance/readiness work. It records what Phase 3
proved, what Phase 3 did not prove, Phase 4 entry criteria, and a future plan
for the historical `industrial-cognitive-phase2` directory naming debt. It does
not rename the directory and does not approve provider expansion, industrial
integration, retry/background provider calls, API behavior, frontend behavior,
work orders, complex permissions, or production-control behavior.

## Phase 3.9 Scope

Phase 3.9 performs the workspace naming cleanup:

- cleanup record in `docs/phase3_9_workspace_naming_cleanup.md`,
- regression tests in `tests/test_phase3_workspace_naming_cleanup.py`,
- implementation plan in
  `docs/superpowers/plans/2026-06-03-phase3-9-workspace-naming-cleanup.md`.

The tracked workspace directory was renamed from `industrial-cognitive-phase2`
to `industrial-cognitive-system` in the source project. This standalone public
package is named `industrial-cognitive-phase3`. No runtime/provider/API/frontend
behavior changed.

## Out Of Scope For Phase 2.1

Real live-provider adapters are intentionally out of scope. Do not add provider
SDKs, API keys, credentials, network model calls, prompt/response retention, or
provider-specific compliance policy in this stage. Those belong to a later
Phase 2.x decision.

The system still does not:

- connect to real CNC/PLC/SCADA,
- perform automatic shutdown,
- automatically change machining parameters,
- connect OPC-UA/MQTT,
- connect MES/ERP/CMMS,
- add complex work orders or permissions,
- introduce LangGraph,
- let LLM/Agent output participate in deterministic anomaly detection,
- let LLM/Agent output participate in final safety review.

Provider output can only create `draft` candidate review-support material.

## Provider Configuration

Default mode is local deterministic generation:

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=deterministic_local_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=false
INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_TIMEOUT_SECONDS=30
```

Fake-provider examples:

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=fake_success_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=true
```

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=fake_failure_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=true
INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
```

With live mode disabled, a configured fake provider is not called. The request
uses deterministic fallback and records `disabled_fallback` audit metadata.

Real-provider configuration for manual-only runs:

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=real_provider_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=true
INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_VENDOR=deepseek_anthropic
INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL=deepseek-v4-pro[1m]
INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL=https://api.deepseek.com/anthropic
INDUSTRIAL_PHASE2_LIVE_PROVIDER_TIMEOUT_SECONDS=60
INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY=<set outside repo>
```

`DEEPSEEK_API_KEY` is accepted for compatibility with the PoC config. Do not
write API keys into this repository. `GET /api/provider/status` reports
`network_model_calls_enabled=false` unless the separate manual smoke-test flag
`INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED=true` is also set.

Manual live smoke must be triggered through:

```text
POST /api/events/{event_id}/provider-smoke-test
```

The standard candidate endpoint remains deterministic/fallback-only for
`real_provider_v1`.

## Run

```powershell
cd "D:\crewAI\industrial-cognitive-phase3"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

Open:

```text
http://127.0.0.1:8076
```

## Verify

```powershell
cd "D:\crewAI\industrial-cognitive-phase3"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
python scripts/phase3_governance_gate_check.py
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
python scripts/phase3_release_evidence_snapshot.py
```

Tests use temporary SQLite runtime databases. Frozen fixtures and seed data must
not be modified by provider-boundary tests.
