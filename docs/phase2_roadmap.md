# Phase 2 Roadmap

Date: 2026-06-01

## Positioning

Phase 2 is a provider-gated cognitive assistant prototype. The core product
rule remains unchanged: provider output can only create draft candidate
review-support material and must not participate in deterministic anomaly
detection, final safety review, or equipment-control decisions.

## Route

### Phase 2.1: Fake Provider Boundary

Status: implemented.

Scope:
- provider interface,
- configuration parser,
- fake success provider,
- fake failure provider,
- provider audit table,
- provider output validation gates,
- deterministic fallback,
- tests proving live-disabled mode makes no provider call.

### Phase 2.2: Audit Visibility And Readiness Hardening

Status: implemented.

Scope:
- provider readiness/status API,
- provider audit query API,
- frontend provenance and audit display,
- fake-provider demo flows for success, disabled fallback, and failed fallback,
- docs and tests proving real providers remain out of scope.

### Phase 2.3: Real Provider Adapter Design Only

Status: design complete.

Scope:
- secret handling outside the repository,
- prompt/response retention and redaction policy,
- timeout, retry, and rate-limit policy,
- provider-specific failure taxonomy,
- compliance and audit review checklist.

No real provider adapter should be implemented in this phase.

Design document:

```text
docs/superpowers/specs/2026-06-02-phase2-3-real-provider-adapter-design.md
```

### Phase 2.4: First Real Provider Adapter

Status: implemented after explicit approval.

Scope:
- one explicitly approved `real_provider_v1` adapter for the PoC-derived
  DeepSeek Anthropic-compatible configuration,
- default disabled,
- mocked-transport tests as default verification,
- no checked-in secrets,
- no CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  parameter changes, complex work orders, complex permissions, or LangGraph,
- provider output remains draft review-support material only.

Implementation plan:

```text
docs/superpowers/plans/2026-06-02-phase2-4-first-real-provider-adapter.md
```

Implementation must not start until `docs/phase2_4_approval_record.md` exists
with `approval_status: approved`.

### Phase 2.5: Manual Live Smoke Readiness

Status: implemented.

Scope:
- readiness flags for adapter availability, live mode, secret presence, base
  URL, model, manual smoke flag, and network-call allowance,
- explicit single-event `POST /api/events/{event_id}/provider-smoke-test`,
- normal candidate report generation remains separated from live transport,
- sanitized audit reason codes for missing secret/base URL/model, disabled
  manual smoke, timeout, invalid response, and provider unavailable,
- documentation that Phase 2.5 is not production integration.

Implementation plan:

```text
docs/superpowers/plans/2026-06-02-phase2-5-manual-live-smoke-readiness.md
```

Manual smoke readiness record:

```text
docs/phase2_5_manual_live_smoke_readiness.md
```

### Phase 2.6: Manual Live Smoke Operator Console

Status: implemented.

Scope:
- Candidate tab readiness visualization for Phase 2.5 fields,
- explicit `Manual smoke` button gated by `network_call_allowed`,
- operator confirmation before smoke request,
- UI wording that smoke creates one draft candidate only, does not control
  equipment, and does not store raw prompts, raw responses, API keys, or
  Authorization headers,
- documentation that Phase 2.6 is not production integration.

Implementation plan:

```text
docs/superpowers/plans/2026-06-02-phase2-6-manual-live-smoke-operator-console.md
```

Operator console record:

```text
docs/phase2_6_manual_live_smoke_operator_console.md
```

### Phase 2.7: Provider Audit Query And Failure Analysis

Status: implemented.

Scope:
- event-scoped provider audit filters for `status`, `error_code`,
  `provider_name`, and recent-row `limit`,
- sanitized provider audit Markdown export,
- Candidate tab audit filters and failure classification labels,
- documentation that audit visibility remains metadata/fingerprint-only.

Implementation plan:

```text
docs/superpowers/plans/2026-06-02-phase2-7-provider-audit-query-and-failure-analysis.md
```

Audit query record:

```text
docs/phase2_7_provider_audit_query_and_failure_analysis.md
```

### Phase 2.8: Candidate Review Loop And Audit Export

Status: implemented.

Scope:
- engineer-owned candidate quality review fields,
- usefulness and evidence-alignment notes on reviewed/rejected candidates,
- sanitized candidate Markdown export audit records,
- Candidate tab quality review controls and export summaries.

Implementation plan:

```text
docs/superpowers/plans/2026-06-02-phase2-8-candidate-review-loop-and-audit-export.md
```

Review loop record:

```text
docs/phase2_8_candidate_review_loop_and_audit_export.md
```

### Phase 2.9: Manual Smoke Governance And Regression

Status: implemented.

Scope:
- one explicit manual smoke attempt per event in the current runtime database,
- repeated manual smoke returns `429` before provider transport is called,
- provider audit rows expose `trigger_source`,
- Candidate tab displays audit source and manual smoke limit,
- provider regression matrix documents readiness, smoke, fallback, audit, and
  no-retry expectations.

Implementation plan:

```text
docs/superpowers/plans/2026-06-02-phase2-9-manual-smoke-governance-and-regression.md
```

Governance record:

```text
docs/phase2_9_manual_smoke_governance_and_regression.md
```

### Phase 2.10: Final Handoff And Delivery Package

Status: implemented.

Scope:
- final Phase 2 handoff record,
- provider runbook,
- local demo script,
- Phase 3 entry questions as planning input only,
- final verification record.

Implementation plan:

```text
docs/superpowers/plans/2026-06-02-phase2-10-final-handoff-and-delivery-package.md
```

Closeout record:

```text
docs/phase2_10_final_handoff_and_delivery_package.md
```

Supporting records:

```text
docs/provider_runbook.md
docs/phase2_demo_script.md
docs/phase3_entry_questions.md
```

## Post-Phase-2 Planning

### Phase 3.1: Release And Operations Readiness

Status: planning.

Scope:
- release baseline and rollback posture for `v0.2.0-phase2-complete`,
- operations governance for default provider posture, manual smoke, audit
  evidence, verification, and sensitive-information scan expectations,
- no new provider capability, runtime behavior, frontend behavior, industrial
  connector, retry policy, work-order behavior, permission system, or production
  control behavior.

Readiness record:

```text
docs/phase3_1_release_and_operations_readiness.md
```

Subitem records:

```text
docs/phase3_1_1_release_readiness_checklist.md
docs/phase3_1_2_operations_runbook_closeout.md
docs/phase3_1_3_release_candidate_evidence_package.md
```

### Phase 3.2: Governance Decision Pack

Status: planning complete.

Scope:
- provider approval and ownership governance,
- audit security and retention policy,
- provider operations policy,
- Phase 3 entry-question resolution matrix,
- no provider expansion, industrial integration, production provider operation,
  retries, API behavior, frontend behavior, work-order behavior, permission
  system, or equipment-control behavior.

Governance records:

```text
docs/phase3_2_1_provider_approval_and_ownership.md
docs/phase3_2_2_audit_security_and_retention_policy.md
docs/phase3_2_3_provider_operations_policy.md
docs/phase3_2_entry_questions_resolution_matrix.md
```

### Phase 3.3: Governance Gate Automation

Status: planning complete.

Scope:
- local governance gate checker,
- approval record template,
- negative and planning-only approval record test fixtures,
- handoff documentation for what the gate proves and cannot prove,
- no provider expansion, industrial integration, production provider operation,
  retry/background provider calls, API behavior, frontend behavior, work-order
  behavior, permission system, or equipment-control behavior.

Governance gate records:

```text
docs/phase3_3_1_approval_record_template.md
docs/templates/phase3_approval_record_template.md
docs/phase3_3_governance_gate_automation.md
scripts/phase3_governance_gate_check.py
```

### Phase 3.4: Governance Evidence And Drift Detection

Status: planning complete.

Scope:
- governance evidence manifest guidance,
- reusable governance evidence manifest template,
- documentation drift scanning for unsafe authorization claims,
- drift fixtures for unsafe and safe planning text,
- no provider expansion, industrial integration, production provider operation,
  retry/background provider calls, API behavior, frontend behavior, work-order
  behavior, permission system, or equipment-control behavior.

Governance evidence records:

```text
docs/phase3_4_1_governance_evidence_manifest.md
docs/templates/phase3_governance_evidence_manifest_template.md
docs/phase3_4_governance_evidence_and_drift_detection.md
scripts/phase3_governance_gate_check.py
```

### Phase 3.5: Release Evidence Snapshot Automation

Status: planning complete.

Scope:
- local release evidence snapshot schema,
- reusable JSON snapshot template,
- local generator that records governance gate output, documentation drift scan
  output, fixture feedback hash, Git HEAD, working tree status, verification
  command references, rollback target, and persistent safety boundary,
- no provider expansion, industrial integration, production provider operation,
  retry/background provider calls, API behavior, frontend behavior, work-order
  behavior, permission system, or equipment-control behavior.

Release evidence snapshot records:

```text
docs/phase3_5_1_release_evidence_snapshot_schema.md
docs/templates/phase3_release_evidence_snapshot_template.json
docs/phase3_5_release_evidence_snapshot_automation.md
scripts/phase3_release_evidence_snapshot.py
```

### Phase 3.6: Release Evidence Closeout

Status: implemented.

Scope:
- generated local release evidence snapshot,
- closeout record for gate, drift, fixture hash, Git HEAD/status, and
  verification command references,
- no provider expansion, industrial integration, production provider operation,
  retry/background provider calls, API behavior, frontend behavior, work-order
  behavior, permission system, or equipment-control behavior.

Release evidence closeout records:

```text
docs/phase3_6_release_evidence_closeout.md
docs/phase3_6_release_evidence_snapshot.json
tests/test_phase3_release_evidence_closeout.py
```

### Phase 3.7: Deferred Decisions Register

Status: implemented.

Scope:
- deferred decisions register built from Phase 3 entry questions and the Phase
  3.2 resolution matrix,
- classification of answered, deferred, and `blocked_pending_approval` topics,
- explicit Phase 4 entry criteria for later planning,
- no provider expansion, industrial integration, production provider operation,
  retry/background provider calls, API behavior, frontend behavior, work-order
  behavior, permission system, or equipment-control behavior.

Deferred decisions register records:

```text
docs/phase3_7_deferred_decisions_register.md
tests/test_phase3_deferred_decisions_register.py
docs/superpowers/plans/2026-06-03-phase3-7-deferred-decisions-register.md
```

### Phase 3.8: Final Handoff And Workspace Naming Cleanup Plan

Status: implemented.

Scope:
- final Phase 3 governance/readiness handoff,
- record of what Phase 3 proved and did not prove,
- Phase 4 entry criteria tied to Phase 3.7 deferred decisions,
- future cleanup plan for the historical `industrial-cognitive-phase2`
  directory naming debt,
- no directory rename, provider expansion, industrial integration, production
  provider operation, retry/background provider calls, API behavior, frontend
  behavior, work-order behavior, permission system, or equipment-control
  behavior.

Final handoff records:

```text
docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md
tests/test_phase3_final_handoff.py
docs/superpowers/plans/2026-06-03-phase3-8-final-handoff-and-workspace-naming-cleanup.md
```

### Phase 3.9: Workspace Naming Cleanup

Status: implemented.

Scope:
- actual workspace directory rename from `industrial-cognitive-phase2` to
  `industrial-cognitive-system` in the source project,
- standalone public package name set to `industrial-cognitive-phase3`,
- active README/runbook/roadmap/safety/migration references for the standalone
  Phase 3 package,
- Phase 4 can start from the renamed workspace,
- no provider expansion, industrial integration, production provider operation,
  retry/background provider calls, API behavior, frontend behavior, work-order
  behavior, permission system, runtime database behavior, or equipment-control
  behavior.

Workspace cleanup records:

```text
docs/phase3_9_workspace_naming_cleanup.md
tests/test_phase3_workspace_naming_cleanup.py
docs/superpowers/plans/2026-06-03-phase3-9-workspace-naming-cleanup.md
```
