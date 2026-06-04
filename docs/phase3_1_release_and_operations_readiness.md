# Phase 3.1 Release And Operations Readiness

Date: 2026-06-02

## Position

Phase 3.1 starts Phase 3 with release and operations readiness planning only.
It does not add provider capability, API behavior, frontend behavior, industrial
integration, or production-control behavior.

The current release baseline is:

```text
v0.2.0-phase2-complete
https://github.com/zjwlxylc/industrial-cognitive-project/releases/tag/v0.2.0-phase2-complete
```

## Startup Assumptions

- Do not connect real CNC/PLC/SCADA.
- Do not perform automatic shutdown.
- Do not automatically modify machining parameters.
- Do not connect OPC-UA/MQTT.
- Do not connect MES/ERP/CMMS.
- Do not introduce LangGraph.
- Do not let LLM/Agent output participate in deterministic anomaly detection.
- Do not let LLM/Agent output participate in final safety review.
- Default tests must not call a real provider.
- Phase 3.1 must not add provider execution capability.

Provider output remains draft candidate review-support material only.

## Readiness Workstreams

Subitem records:

```text
docs/phase3_1_1_release_readiness_checklist.md
docs/phase3_1_2_operations_runbook_closeout.md
docs/phase3_1_3_release_candidate_evidence_package.md
```

### Release Governance

- Treat `v0.2.0-phase2-complete` as the immutable Phase 2 release baseline.
- Keep Phase 3.1 changes documentation-only unless a later approval record
  explicitly changes scope.
- Record any Phase 3.1 release candidate as a documentation/readiness candidate,
  not as a provider-capability release.
- Keep rollback guidance simple: return to `v0.2.0-phase2-complete` for the
  last verified Phase 2 runtime baseline.

### Operations Governance

- Keep default provider mode deterministic and local.
- Keep manual real-provider smoke outside default verification.
- Require explicit operator setup before any manual smoke run.
- Keep manual smoke limited to draft candidate review-support material.
- Keep provider audit exports metadata/fingerprint-only.

### Verification Governance

Default Phase 3.1 verification should remain local and non-provider-calling:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .
```

Expected default provider posture:

```text
configured_provider=deterministic_local_v1
live_provider_enabled=False
network_model_calls_enabled=False
network_call_allowed=False
readiness_blockers=[]
```

### Audit And Evidence Governance

- Release notes should cite the verification command results.
- Provider audit evidence must remain sanitized.
- Sensitive-information scans should remain part of release readiness.
- Fixture hashes should be recorded when fixture-backed demo evidence is used.
- Manual smoke evidence, if produced later, must identify operator setup,
  provider mode, event id, timestamp, outcome, and sanitized audit references.

## Phase 3.1 Acceptance Criteria

- This document exists and identifies Phase 3.1 as planning/readiness only.
- Phase 3.1.1 release readiness checklist exists.
- Phase 3.1.2 operations runbook closeout exists.
- Phase 3.1.3 release candidate evidence package exists.
- README, roadmap, runbook, safety boundaries, and Phase 3 entry questions point
  to this readiness record.
- Default verification remains local and must not call a real provider.
- No provider execution path, industrial connector, retry loop, work-order
  policy, permission system, or production-control behavior is added.
- Rollback points to the Phase 2 complete release baseline.

## Deferred Decisions

The following decisions remain outside Phase 3.1 implementation:

- broader real-provider operation,
- retry and backoff policy,
- provider rate-limit policy beyond the current manual smoke limit,
- new provider adapters,
- deployment topology,
- user role model,
- external plant-system integration.

## Phase 3.2 Follow-Up

Phase 3.2 governance decision records are:

```text
docs/phase3_2_1_provider_approval_and_ownership.md
docs/phase3_2_2_audit_security_and_retention_policy.md
docs/phase3_2_3_provider_operations_policy.md
docs/phase3_2_entry_questions_resolution_matrix.md
```

These records classify governance questions only. They do not add provider
execution paths or industrial integration.
