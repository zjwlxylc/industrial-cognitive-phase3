# Phase 3.2 Entry Questions Resolution Matrix

Date: 2026-06-02

## Purpose

This matrix classifies the Phase 3 entry questions into governance answers,
deferred decisions, and blocked scopes. It does not implement Phase 3 provider
capability, runtime behavior, API behavior, frontend behavior, industrial
connectors, retries, work orders, permission systems, or production-control
behavior.

## Answered In Phase 3.2

| Question area | Resolution |
| --- | --- |
| Provider approval process | Broader real-provider operation requires an explicit approval record before implementation. |
| Ownership | Provider configuration owner, secret rotation owner, manual smoke approval owner, audit evidence owner, and release readiness owner are documented roles, not a complex permission system. |
| Audit evidence | Audit and release evidence remain metadata/fingerprint-only. |
| Manual smoke execution | Manual smoke remains the only real-provider execution path. |
| Default verification | Default tests must not call a real provider. |
| Rollback | `v0.2.0-phase2-complete` remains the rollback target. |

## Deferred With Reason

| Question area | Reason |
| --- | --- |
| Retry count, timeout backoff, and queueing | Deferred because retries remain absent and need separate approval. |
| Provider rate-limit policy beyond the current manual smoke limit | Deferred because Phase 3.2 does not define production provider operations. |
| Required candidate quality fields | Deferred because candidate quality review remains engineer-owned metadata only. |
| Search across candidate export audit records | Deferred because no new API or frontend behavior is added. |
| Dashboard metrics | Deferred because Phase 3.2 avoids new UI/product behavior. |
| User role model | Deferred to avoid creating a complex permission system. |
| Deployment topology | Deferred because Phase 3.2 is governance documentation only. |

## Blocked Pending Explicit Approval

| Scope | Blocking reason |
| --- | --- |
| Provider expansion | No provider expansion is approved by Phase 3.2. |
| New provider adapters | New adapters require a specific approval record and implementation plan. |
| Industrial integration | CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, and other plant-system integrations remain out of scope. |
| Production-impacting actions | Automatic shutdown and machining-parameter changes remain blocked. |
| Complex work orders or permissions | Phase 3.2 uses ownership roles only and does not create a complex permission system. |
| LangGraph | LangGraph remains out of scope. |
| LLM/Agent safety decisions | LLM/Agent output must not participate in deterministic anomaly detection or final safety review. |

## Phase 3.3 Entry Gate

Phase 3.3 must not start provider expansion or industrial integration unless:

- the requested scope appears in a written approval record,
- default tests still avoid real provider calls,
- secret handling remains outside the repository,
- audit persistence remains sanitized,
- rollback target is documented,
- safety boundaries are restated in the implementation plan.

Phase 3.3 implements this as local governance gate automation only:

```text
docs/phase3_3_1_approval_record_template.md
docs/templates/phase3_approval_record_template.md
docs/phase3_3_governance_gate_automation.md
scripts/phase3_governance_gate_check.py
```

Passing the local gate does not approve provider expansion, new provider
adapters, industrial integration, retries, background provider calls, API
behavior, frontend behavior, work orders, complex permissions, or
production-control behavior.

## Phase 3.7 Handoff

Phase 3.7 carries unresolved and blocked items into:

```text
docs/phase3_7_deferred_decisions_register.md
```

The register preserves the same classification boundary: answered decisions are
current-scope governance answers, deferred decisions are later planning inputs,
and `blocked_pending_approval` decisions require a separate approval record
before implementation. Deferred decision does not equal approval.

## Persistent Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.
Provider output remains draft candidate review-support material only.
