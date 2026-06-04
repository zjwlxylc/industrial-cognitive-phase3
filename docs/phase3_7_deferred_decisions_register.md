# Phase 3.7 Deferred Decisions Register

Date: 2026-06-03

## Purpose

Phase 3.7 turns the Phase 3 entry questions and the Phase 3.2 resolution
matrix into a deferred decisions register. It records what is already answered,
what remains deferred, what is blocked pending explicit approval, and what
should be considered as a later-phase entry criterion.

Phase 3.7 is documentation and governance only. It does not add provider
capability, provider execution paths, API behavior, frontend behavior,
industrial connectors, retries, background provider calls, work-order behavior,
permission systems, or production-control behavior.

Deferred decision does not equal approval.

## Source Evidence

```text
docs/phase3_entry_questions.md
docs/phase3_2_entry_questions_resolution_matrix.md
docs/phase3_6_release_evidence_closeout.md
docs/phase3_6_release_evidence_snapshot.json
docs/phase3_1_1_release_readiness_checklist.md
docs/provider_runbook.md
docs/safety_boundaries.md
```

`docs/phase3_6_release_evidence_snapshot.json` is an evidence reference only.
It is not an approval record and not a production safety proof.

## Register Schema

Each entry uses these fields:

```text
decision_id
topic
current_status
why_deferred
required_owner
required_approval
safety_boundary
next_phase_candidate
evidence_reference
default_tests_call_real_provider=false
```

Allowed `current_status` values:

```text
answered
deferred
blocked_pending_approval
```

## Deferred Decisions Register

| decision_id | topic | current_status | why_deferred | required_owner | required_approval | safety_boundary | next_phase_candidate | evidence_reference | default_tests_call_real_provider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P3.7-DD-001 | retries / retry policy | blocked_pending_approval | Retries, timeout backoff, queueing, background retry, and retry/background provider call behavior remain absent. | provider operations owner | Explicit approval record before any retry design or implementation. | No retry/background provider call. | Phase 4 entry criteria only after approval. | `docs/phase3_2_entry_questions_resolution_matrix.md`; `docs/provider_runbook.md` | false |
| P3.7-DD-002 | rate limits | deferred | The current per-event manual smoke limit is not a production provider rate limiter. Broader rate limits need a separate operating model. | provider operations owner | Explicit approval record before any production provider rate-limit policy. | Manual smoke remains explicit and operator-controlled. | Phase 4 provider operations planning. | `docs/phase3_2_3_provider_operations_policy.md`; `docs/provider_runbook.md` | false |
| P3.7-DD-003 | provider security | deferred | Current evidence covers metadata/fingerprint-only audit posture and secret exclusion, but does not prove provider security, network isolation, or secret rotation readiness. | security review owner | Security review and approval record before broader provider operation. | No checked-in secrets, API keys, raw prompts, raw responses, or Authorization headers. | Phase 4 security review gate. | `docs/phase3_2_2_audit_security_and_retention_policy.md`; `docs/phase3_6_release_evidence_closeout.md` | false |
| P3.7-DD-004 | prompt/response retention | answered | Current policy answers the present scope: raw prompts and raw responses are not persisted. Any different retention behavior remains outside scope. | audit evidence owner | Approval required before storing raw or additional provider material. | Provider audit remains metadata/fingerprint-only. | Revisit only with approved retention change. | `docs/phase3_2_2_audit_security_and_retention_policy.md`; `docs/safety_boundaries.md` | false |
| P3.7-DD-005 | metadata retention | deferred | Phase 3.2 proposes sanitized metadata retention for readiness review, but Phase 3.7 does not implement retention controls or storage changes. | audit evidence owner | Approval required for a changed retention window or external archive process. | Metadata must remain sanitized. | Phase 4 audit retention policy. | `docs/phase3_2_2_audit_security_and_retention_policy.md` | false |
| P3.7-DD-006 | dashboard metrics | deferred | Operator metrics were identified as useful, but Phase 3.7 adds no API or frontend feature and does not define production-control metrics. | product owner | Product approval before new metrics or UI work. | No new API or frontend feature. | Phase 4 product metric entry criteria. | `docs/phase3_entry_questions.md`; `docs/phase3_2_entry_questions_resolution_matrix.md` | false |
| P3.7-DD-007 | roles and permissions | deferred | Ownership roles are documented, but no complex permission system is introduced. Any role model beyond ownership remains deferred. | release readiness owner | Approval required before permission model design. | No complex work-order or complex permission system. | Phase 4 lightweight role review. | `docs/phase3_2_1_provider_approval_and_ownership.md`; `docs/phase3_2_entry_questions_resolution_matrix.md` | false |
| P3.7-DD-008 | work-order boundary | blocked_pending_approval | Work-order behavior is outside the current review-support scope. | operations owner | Explicit approval record before any work-order workflow. | No complex work-order or complex permission system. | Later operations workflow planning. | `docs/safety_boundaries.md`; `docs/phase3_2_entry_questions_resolution_matrix.md` | false |
| P3.7-DD-009 | MES/ERP/CMMS boundary | blocked_pending_approval | Enterprise system integration remains outside scope and has no approval record. | industrial integration owner | Explicit approval record and implementation plan before any integration work. | No MES/ERP/CMMS. | Later industrial integration discovery only. | `docs/phase3_entry_questions.md`; `docs/safety_boundaries.md` | false |
| P3.7-DD-010 | OPC-UA/MQTT boundary | blocked_pending_approval | Plant messaging integration remains outside scope and has no approval record. | industrial integration owner | Explicit approval record and implementation plan before any integration work. | No OPC-UA/MQTT. | Later industrial integration discovery only. | `docs/phase3_entry_questions.md`; `docs/safety_boundaries.md` | false |
| P3.7-DD-011 | CNC/PLC/SCADA boundary | blocked_pending_approval | Real equipment and control-system integration remain outside scope and have no approval record. | industrial safety owner | Explicit approval record and production safety review before any integration work. | No real CNC/PLC/SCADA integration. | Later industrial integration discovery only. | `docs/phase3_entry_questions.md`; `docs/safety_boundaries.md` | false |
| P3.7-DD-012 | real provider expansion boundary | blocked_pending_approval | Phase 3.7 does not add or broaden provider adapters or execution paths. | provider configuration owner | Explicit approval record before provider expansion. | No new provider adapter or provider execution path. | Phase 4 provider expansion entry criteria only after approval. | `docs/phase3_2_1_provider_approval_and_ownership.md`; `docs/phase3_6_release_evidence_closeout.md` | false |
| P3.7-DD-013 | production safety proof boundary | blocked_pending_approval | Release evidence cannot prove plant safety, real provider readiness, industrial-system readiness, operator training, or deployment readiness. | industrial safety owner | Separate safety case and accountable approval before production-impacting use. | LLM/Agent does not participate in deterministic anomaly detection or final safety review. | Phase 4 safety-case prerequisites. | `docs/phase3_6_release_evidence_closeout.md`; `docs/phase3_6_release_evidence_snapshot.json` | false |
| P3.7-DD-014 | Phase 4 entry criteria | deferred | Phase 4 may only begin from explicit, narrow entry criteria rather than from Phase 3 evidence alone. | release readiness owner | Phase 4 plan approval with boundaries restated. | Deferred decision does not equal approval. | Phase 4 entry criteria. | `docs/phase3_entry_questions.md`; `docs/phase3_2_entry_questions_resolution_matrix.md` | false |

## Phase 4 Entry Criteria

Before any later phase uses this register as input, the plan must show:

- the requested scope maps to one or more `decision_id` entries,
- every `blocked_pending_approval` entry has a separate written approval record
  before implementation,
- default tests still keep `default_tests_call_real_provider=false`,
- provider audit remains metadata/fingerprint-only,
- secret handling remains outside the repository,
- rollback remains tied to `v0.2.0-phase2-complete` until replaced by a later
  approved baseline,
- safety boundaries are restated in the implementation plan,
- release evidence is not described as provider security proof, production
  safety proof, or industrial-system readiness proof.

Phase 3.8 records the final Phase 3 handoff and workspace naming cleanup plan:

```text
docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md
```

That handoff closes Phase 3 as governance/readiness work. It does not approve
any deferred or `blocked_pending_approval` item.

## Persistent Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No new provider adapter or provider execution path.
No new API or frontend feature.
No retry/background provider call.
No complex work-order or complex permission system.
LLM/Agent does not participate in deterministic anomaly detection or final safety review.
Default tests must not call a real provider.
Provider output remains draft candidate review-support material only.
