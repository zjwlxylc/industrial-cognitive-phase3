# 安全边界

本 MVP 只用于工程师复核演示，不对真实生产设备产生控制动作。

必须坚持：

- 不接真实 CNC/PLC/SCADA。
- 不做自动停机。
- 不自动修改加工参数。
- 不接 OPC-UA/MQTT。
- 不接 MES/ERP/CMMS。
- 不引入复杂工单系统。
- 不引入复杂权限系统。
- 暂不引入 LangGraph。
- LLM 不参与确定性异常检测。
- LLM 不参与最终安全审查。
- 所有生产影响类建议必须人工确认。

当前数据来自 frozen fixture。页面上展示的建议只是诊断辅助和复核材料，不是控制指令。


## Round17 Closeout Boundary

The MVP ends after local offline engineer review, deterministic candidate report
generation, Markdown export, and live-provider boundary design/planning.

Still outside MVP scope:

```text
Real live-provider adapters.
Provider credentials or secrets.
Network model calls from the MVP runtime.
Prompt/response retention behavior.
Provider-specific compliance and audit policy.
```

These belong to Phase 2 and must remain gated, audited, default off, and limited
to draft review-support material.

## Phase 2.1 Provider Boundary

Phase 2.1 adds only fake provider adapters. It does not add real live-provider
adapters, provider SDKs, API keys, credentials, or real network model calls.

Provider output is validated and can only create `draft` candidate review-support
material. It must not change review state, case status, feedback, deterministic
anomaly detection, final safety review, or any equipment-control behavior.

## Phase 2.4 Real Provider Boundary

Phase 2.4 adds one approval-gated `real_provider_v1` adapter for draft candidate
review-support material only. The approved provider shape comes from the PoC
configuration: `deepseek_anthropic`, `deepseek-v4-pro[1m]`, and
`https://api.deepseek.com/anthropic`.

The PoC API key must not be copied into Phase 2. Secrets are read only from
environment variables such as `INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY` or
`DEEPSEEK_API_KEY`.

Default tests use mocked transports and do not make real network model calls.
Manual live smoke testing requires explicit operator setup and remains outside
normal pytest verification.

## Phase 2.5 Manual Smoke Boundary

Phase 2.5 adds readiness visibility and a single-event manual smoke endpoint,
not production provider integration.

The normal candidate report endpoint does not call `real_provider_v1` live
transport. Manual live smoke requires the explicit endpoint:

```text
POST /api/events/{event_id}/provider-smoke-test
```

The smoke endpoint can only create `draft` candidate review-support material.
It must not update deterministic anomaly detection, final safety review,
equipment state, machining parameters, work orders, or external plant systems.

Provider status and audit data remain sanitized. The runtime must not store or
return raw prompts, raw responses, API keys, Authorization headers, or secrets.

## Phase 2.6 Operator UI Boundary

Phase 2.6 makes manual smoke readiness visible in the local UI. It does not add
production provider integration or external industrial-system connectivity.

The `Manual smoke` button is an operator-controlled request for one draft
candidate report. It is disabled until readiness gates pass and asks for
confirmation before calling the explicit smoke endpoint.

The UI must not present provider output as final safety review, deterministic
anomaly detection, a work order, an equipment command, or a machining-parameter
change.

## Phase 2.7 Audit Visibility Boundary

Phase 2.7 improves provider audit filtering, failure classification, and
sanitized Markdown export. It does not add production provider integration or
new provider execution paths.

Provider audit JSON and Markdown export must remain metadata/fingerprint-only.
They must not include raw prompts, raw provider responses, API keys,
Authorization headers, or secrets.

Failure labels are explanatory UI text only. They must not change review state,
candidate status, final safety review, anomaly detection, equipment state, or
machining parameters.

## Phase 2.8 Candidate Review And Export Boundary

Phase 2.8 adds engineer-owned candidate quality review metadata and sanitized
candidate Markdown export audit summaries. It does not add provider execution
paths, production provider integration, or external industrial-system
connectivity.

Candidate quality review fields must not change deterministic event review
state, case status, anomaly detection, final safety review, equipment state,
machining parameters, work orders, or external plant systems.

Candidate export audit records must remain metadata-only. They must not store
Markdown content, raw provider prompts, raw provider responses, API keys,
Authorization headers, or secrets.

## Phase 2.9 Manual Smoke Governance Boundary

Phase 2.9 adds governance metadata and a per-event manual smoke limit. It does
not add production provider integration, automatic retries, or external
industrial-system connectivity.

Repeated manual smoke attempts are blocked before provider transport. This
limit must not be interpreted as a production rate limiter, work-order policy,
permission system, or plant-control safeguard.

Provider audit `trigger_source` is explanatory metadata only. It must not
change review state, candidate status, final safety review, anomaly detection,
equipment state, machining parameters, work orders, or external plant systems.

## Phase 2.10 Closeout Boundary

Phase 2.10 is a documentation and verification closeout. It adds the final
handoff record, provider runbook, local demo script, and Phase 3 entry
questions.

It does not add provider execution paths, API behavior, frontend features,
automatic retries, production provider integration, external industrial-system
connectivity, or Phase 3 implementation.

The Phase 3 entry questions are planning input only. They must not be treated as
approval to connect CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic
shutdown, machining-parameter changes, complex work orders, complex
permissions, or LangGraph.

## Phase 3.1 Release And Operations Readiness Boundary

Phase 3.1 is release and operations readiness planning only. It does not add
provider execution paths, API behavior, frontend behavior, retry behavior,
production provider integration, external industrial-system connectivity, work
orders, permission systems, or plant-control behavior.

The Phase 3.1 readiness record is:

```text
docs/phase3_1_release_and_operations_readiness.md
```

Phase 3.1 preserves the standing boundary:

```text
No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.

## Phase 3.4 Governance Evidence And Drift Detection Boundary

Phase 3.4 adds local governance evidence manifest guidance and documentation
drift detection. It does not add provider capability, provider execution paths,
API behavior, frontend behavior, industrial integrations, retries, background
provider calls, work-order behavior, permission systems, or production-control
behavior.

The Phase 3.4 records are:

```text
docs/phase3_4_1_governance_evidence_manifest.md
docs/templates/phase3_governance_evidence_manifest_template.md
docs/phase3_4_governance_evidence_and_drift_detection.md
scripts/phase3_governance_gate_check.py
```

Passing the local drift scan does not approve real provider access, provider
expansion, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown,
automatic machining-parameter changes, LangGraph, complex permissions, complex
work orders, retries, background provider calls, API changes, frontend features,
or production-control behavior.

## Phase 3.5 Release Evidence Snapshot Boundary

Phase 3.5 adds local release evidence snapshot automation only.

The Phase 3.5 records are:

```text
docs/phase3_5_1_release_evidence_snapshot_schema.md
docs/templates/phase3_release_evidence_snapshot_template.json
docs/phase3_5_release_evidence_snapshot_automation.md
scripts/phase3_release_evidence_snapshot.py
```

The snapshot is evidence only. It does not replace human approval, does not
prove production safety, does not prove provider security, does not prove real
provider readiness, and does not prove industrial-system readiness.

Generating the snapshot does not approve provider expansion, real provider
access, new provider adapters, retries, background provider calls, API changes,
frontend features, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work orders,
complex permissions, automatic shutdown, automatic machining-parameter changes,
LangGraph, or production-control behavior.

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.
```

## Phase 3.6 Release Evidence Closeout Boundary

Phase 3.6 adds a generated local release evidence snapshot and a closeout
record only.

The Phase 3.6 records are:

```text
docs/phase3_6_release_evidence_closeout.md
docs/phase3_6_release_evidence_snapshot.json
tests/test_phase3_release_evidence_closeout.py
```

The closeout is evidence documentation only. It does not prove production
safety, does not prove provider security, does not prove real provider
readiness, and does not prove industrial-system readiness.

Completing the closeout does not approve provider expansion, real provider
access, new provider adapters, retries, background provider calls, API changes,
frontend features, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work orders,
complex permissions, automatic shutdown, automatic machining-parameter changes,
LangGraph, or production-control behavior.

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.

## Phase 3.7 Deferred Decisions Register Boundary

Phase 3.7 adds a deferred decisions register only.

The Phase 3.7 records are:

```text
docs/phase3_7_deferred_decisions_register.md
tests/test_phase3_deferred_decisions_register.py
```

The register does not approve provider expansion, real provider access, new
provider adapters, retries, background provider calls, API changes, frontend
features, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work orders, complex
permissions, automatic shutdown, automatic machining-parameter changes,
LangGraph, or production-control behavior.

Deferred decision does not equal approval.

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.

## Phase 3.8 Final Handoff Boundary

Phase 3.8 adds a final handoff and workspace naming cleanup plan only.

The Phase 3.8 records are:

```text
docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md
tests/test_phase3_final_handoff.py
```

The handoff does not rename the directory and does not approve provider
expansion, real provider access, new provider adapters, retries, background
provider calls, API changes, frontend features, CNC/PLC/SCADA, OPC-UA/MQTT,
MES/ERP/CMMS, work orders, complex permissions, automatic shutdown, automatic
machining-parameter changes, LangGraph, or production-control behavior.

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.

## Phase 3.9 Workspace Naming Cleanup Boundary

Phase 3.9 performs the actual workspace directory rename from
`industrial-cognitive-phase2` to `industrial-cognitive-system`.

The Phase 3.9 records are:

```text
docs/phase3_9_workspace_naming_cleanup.md
tests/test_phase3_workspace_naming_cleanup.py
```

The cleanup does not add or approve provider expansion, real provider access,
new provider adapters, retries, background provider calls, API changes,
frontend features, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work orders,
complex permissions, automatic shutdown, automatic machining-parameter
changes, LangGraph, runtime behavior, or production-control behavior.

This standalone public package is named `industrial-cognitive-phase3`. The
standalone packaging does not add provider expansion, industrial-system access,
runtime behavior, API behavior, frontend behavior, or production-control
behavior.

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.

## Phase 3.2 Governance Decision Pack Boundary

Phase 3.2 is governance documentation only. It documents provider approval,
ownership, audit security, retention, operations policy, and Phase 3
entry-question classification.

The Phase 3.2 records are:

```text
docs/phase3_2_1_provider_approval_and_ownership.md
docs/phase3_2_2_audit_security_and_retention_policy.md
docs/phase3_2_3_provider_operations_policy.md
docs/phase3_2_entry_questions_resolution_matrix.md
```

Phase 3.2 does not add provider capability, provider execution paths, API
behavior, frontend behavior, industrial integrations, retries, work-order
behavior, permission systems, or production-control behavior.

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.

## Phase 3.3 Governance Gate Automation Boundary

Phase 3.3 adds a local governance gate checker, approval record template,
approval record fixtures, and handoff documentation.

The Phase 3.3 records are:

```text
docs/phase3_3_1_approval_record_template.md
docs/templates/phase3_approval_record_template.md
docs/phase3_3_governance_gate_automation.md
scripts/phase3_governance_gate_check.py
```

Phase 3.3 does not add provider capability, provider execution paths, API
behavior, frontend behavior, industrial integrations, retries, background
provider calls, work-order behavior, permission systems, or production-control
behavior.

Passing the local governance gate does not approve real provider access,
provider expansion, CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic
shutdown, automatic machining-parameter changes, LangGraph, complex
permissions, or complex work orders.

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.
