# Phase 2 Provider Runbook

This provider runbook explains the current Phase 2 provider modes, operator
checks, audit paths, and safety boundaries.

## Default Mode

Default mode is deterministic and local:

```text
INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER=deterministic_local_v1
INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED=false
INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK=deterministic_local_v1
```

Default tests must not call a real provider.

## Fake Provider Demo Modes

Fake success:

```powershell
$env:INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER="fake_success_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED="true"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK="deterministic_local_v1"
```

Fake failure with deterministic fallback:

```powershell
$env:INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER="fake_failure_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED="true"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK="deterministic_local_v1"
```

## Real Provider Manual Smoke

Manual smoke is explicit and operator-controlled. It is not part of default
pytest verification.

Required settings:

```powershell
$env:INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER="real_provider_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED="true"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK="deterministic_local_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_VENDOR="deepseek_anthropic"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL="deepseek-v4-pro[1m]"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL="https://api.deepseek.com/anthropic"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY="<set outside repo>"
$env:INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED="true"
```

Smoke endpoint:

```text
POST /api/events/{event_id}/provider-smoke-test
```

Manual smoke limit:

```text
one explicit manual smoke attempt per event in the current runtime database
```

Repeated manual smoke attempts return `429` before provider transport is called.

## Audit Queries

Provider status:

```text
GET /api/provider/status
```

Event-scoped provider audit:

```text
GET /api/events/{event_id}/provider-runs
GET /api/events/{event_id}/provider-runs?status=failed_fallback
GET /api/events/{event_id}/provider-runs?error_code=provider_error
GET /api/events/{event_id}/provider-runs?provider_name=fake_failure_v1
GET /api/events/{event_id}/provider-runs?limit=3
```

Sanitized Markdown export:

```text
GET /api/events/{event_id}/provider-runs/markdown
```

Audit rows expose fingerprints and metadata only, including `trigger_source`.
They must not expose raw prompts, raw responses, API keys, Authorization
headers, or secrets.

## Failure Taxonomy

Current provider failure codes include:

```text
live_disabled
provider_error
provider_not_found
missing_secret
missing_base_url
missing_model
manual_live_smoke_disabled
provider_timeout
provider_invalid_response
provider_unavailable
```

## Retry Policy

Phase 2.10 keeps retries absent. Any retry policy for real providers must be
explicitly approved later and documented before implementation.

## Phase 3.1 Operations Readiness

Phase 3.1 uses this runbook as operational baseline documentation only. The
readiness record is:

```text
docs/phase3_1_release_and_operations_readiness.md
```

Operational posture for Phase 3.1:

- default mode remains deterministic and local,
- default tests must not call a real provider,
- manual real-provider smoke remains outside default verification,
- manual real-provider smoke remains explicit and operator-controlled,
- audit exports remain metadata/fingerprint-only,
- no retries are added without later approval,
- rollback points to `v0.2.0-phase2-complete` as the last verified Phase 2
  release baseline.

Phase 3.1.2 operations closeout is documented in:

```text
docs/phase3_1_2_operations_runbook_closeout.md
```

## Phase 3.2 Provider Operations Policy

Phase 3.2 provider operations governance is documented in:

```text
docs/phase3_2_1_provider_approval_and_ownership.md
docs/phase3_2_2_audit_security_and_retention_policy.md
docs/phase3_2_3_provider_operations_policy.md
```

Phase 3.2 keeps manual smoke as the only real-provider execution path, keeps
retries absent, and requires an explicit approval record before any broader
real-provider operation or provider expansion.

## Phase 3.3 Governance Gate

Phase 3.3 local governance gate automation is documented in:

```text
docs/phase3_3_1_approval_record_template.md
docs/templates/phase3_approval_record_template.md
docs/phase3_3_governance_gate_automation.md
```

Run:

```powershell
python scripts/phase3_governance_gate_check.py
```

The gate checks required governance docs, persistent boundary language, approval
record required fields, unsafe scopes, and planning-only approval-like records.
It does not call a provider, access the network, modify the runtime database,
add an execution path, or approve real provider or industrial-system access.

## Phase 3.4 Governance Evidence And Drift Detection

Phase 3.4 governance evidence and drift detection is documented in:

```text
docs/phase3_4_1_governance_evidence_manifest.md
docs/templates/phase3_governance_evidence_manifest_template.md
docs/phase3_4_governance_evidence_and_drift_detection.md
```

Run:

```powershell
python scripts/phase3_governance_gate_check.py --format json
python scripts/phase3_governance_gate_check.py --scan-docs docs --format json
```

The drift scanner is local documentation evidence only. It does not call a
provider, access the network, modify the runtime database, approve provider
expansion, or approve industrial-system access.

## Phase 3.5 Release Evidence Snapshot

Phase 3.5 release evidence snapshot automation is documented in:

```text
docs/phase3_5_1_release_evidence_snapshot_schema.md
docs/templates/phase3_release_evidence_snapshot_template.json
docs/phase3_5_release_evidence_snapshot_automation.md
```

Run:

```powershell
python scripts/phase3_release_evidence_snapshot.py
```

The snapshot records local gate/drift output, fixture hash, Git HEAD, working
tree status, verification command references, rollback target, and safety
boundary summary. It does not call a provider, access the network, modify the
runtime database, run heavyweight verification commands, approve provider
expansion, or approve industrial-system access.

## Phase 3.6 Release Evidence Closeout

Phase 3.6 release evidence closeout is documented in:

```text
docs/phase3_6_release_evidence_closeout.md
docs/phase3_6_release_evidence_snapshot.json
```

The closeout is local evidence documentation only. It does not call a provider,
access the network, modify the runtime database, approve provider expansion, or
approve industrial-system access.

## Phase 3.7 Deferred Decisions Register

Phase 3.7 deferred decision handoff is documented in:

```text
docs/phase3_7_deferred_decisions_register.md
```

The register classifies remaining decisions for retries, rate limits, provider
security, retention, dashboard metrics, roles, work orders, industrial
integration boundaries, real provider expansion, production safety proof, and
Phase 4 entry criteria. It is documentation only. Deferred decision does not
equal approval.

## Phase 3.8 Final Handoff

Phase 3.8 final handoff and workspace naming cleanup planning is documented in:

```text
docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md
```

The handoff closes Phase 3 as governance/readiness work and records Phase 4
entry criteria. It does not rename the directory, approve provider expansion,
approve industrial-system access, add provider execution paths, or add runtime,
API, frontend, retry, work-order, permission, or production-control behavior.

## Phase 3.9 Workspace Naming Cleanup

Phase 3.9 workspace naming cleanup is documented in:

```text
docs/phase3_9_workspace_naming_cleanup.md
```

The active standalone package name is now `industrial-cognitive-phase3`. The
cleanup does not change provider modes, manual smoke behavior, audit behavior,
retry policy, runtime behavior, API behavior, frontend behavior, or safety
boundary.

## Safety Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No complex work orders or permissions.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection or final safety
review.
Default tests must not call a real provider.

Provider output can only create draft candidate review-support material.
