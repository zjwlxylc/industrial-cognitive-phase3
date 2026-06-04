# Migration Log

## 2026-05-30 round6_mvp_project_scaffold

来源工程：

```text
../industrial-cognitive-poc/
```

迁移目标：

```text
industrial-cognitive-mvp/
```

完成内容：

- 新建独立 MVP 工程目录。
- 从 PoC `outputs/rounds/round5_interactive_review_mvp/` 冻结事件、报告、反馈和 LLM trace。
- 从 PoC round5 归档中的 `inputs/timeseries/round3/long_spindle_timeseries.csv` 冻结长时序数据。
- 搭建 FastAPI 后端。
- 拆分 MVP API contract。
- 迁移 round5 静态前端能力。
- 新增 README、架构、安全边界、API contract 文档。
- 自动测试通过：`3 passed`。
- API 验证通过：fixture 为 `current_snapshot`，事件数 3，LLM trace 为 `12/12` 成功，fallback 为 0。
- 浏览器验证通过：事件列表、报告下载入口、异常窗口聚焦按钮、Agent evidence_id 联动、反馈历史和反馈保存均可用。

明确未迁移：

- PoC 异常检测 pipeline。
- DeepSeek live LLM 调用。
- Agent prompt 和适配器实验代码。
- 安全审查实现代码。
- 分轮归档机制。

这些仍保留在 `industrial-cognitive-poc/`。

验证备注：

- 浏览器截图保存时遇到 CDP screenshot timeout，但 DOM/API/交互验证均已通过。

## 2026-05-31 round8_review_workflow_and_case_learning

目标：
```text
把工程师复核完成的事件沉淀为轻量案例草稿，并继续写入 SQLite 运行时数据库。
```

完成内容：
- 新增 `case_base_entries` SQLite 表。
- 新增案例 DTO、SQLite store 方法、review state service 方法和 case API 路由。
- 新增 API：
  - `GET /api/cases`
  - `GET /api/cases/{case_id}`
  - `POST /api/events/{event_id}/case-draft`
  - `PATCH /api/cases/{case_id}`
- 前端新增 `Cases` tab 和 `Create case draft` 动作。
- 案例草稿由 frozen fixture event/report、SQLite review state 和工程师 feedback 确定性生成，不调用实时 LLM。
- 重复为同一事件生成默认案例草稿会返回 `409`。
- 测试覆盖：案例生成、重复生成拒绝、案例列表/详情、案例更新。

继续保持的安全边界：
- 不接真实 CNC/PLC/SCADA。
- 不做自动停机。
- 不自动修改加工参数。
- 不接 OPC-UA/MQTT。
- 不接 MES/ERP/CMMS。
- 不引入复杂工单系统或复杂权限系统。
- 暂不引入 LangGraph。
- LLM 不参与确定性异常检测或最终安全审查。

## 2026-05-31 round9_deterministic_similar_case_retrieval

Goal:
```text
Use existing SQLite case_base_entries to show deterministic similar cases for a selected event.
```

Completed:
- Added `GET /api/events/{event_id}/similar-cases`.
- Added deterministic scoring with returned `score` and `match_reasons`.
- Excludes cases whose `source_event_id` matches the selected event.
- Frontend `Cases` tab now shows read-only `Similar cases` for the selected event.
- Tests cover empty case base, ranking and reasons, same-source exclusion, unknown event 404, and fixture non-write behavior.

Scoring:
```text
+50 same anomaly_type
+20 same component_id
+10 same machine_id
+10 active case_status
```

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No LLM, embeddings, vector database, or LLM reranking for similar-case retrieval.

## 2026-05-31 round10_review_workflow_refinement

Goal:
```text
Refine the human review workstation with explicit review reopening and frontend case editing.
```

Completed:
- Added `reopen_review -> viewed` as a manual review correction action.
- Allowed reopen from `confirmed`, `rejected`, and `archived`.
- Added `review_reopened` timeline entries.
- Kept invalid reopen attempts, such as `unreviewed -> viewed` via `reopen_review`, rejected with `400`.
- Frontend review actions now expose `Reopen` only from legal review states.
- Frontend `Cases` tab now exposes compact editable case-base forms for `title`, `confirmed_cause`, `final_action`, `applicability_notes`, and `case_status`.
- Similar cases remain read-only.

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No LLM, embeddings, vector database, or LLM reranking introduced in round10.

## 2026-05-31 round11_mvp_hardening_and_handoff

Goal:
```text
Package the MVP for repeatable local demonstration, verification, reset, and handoff.
```

Completed:
- Added `scripts/reset_runtime_state.py` for resetting SQLite runtime state.
- Reset utility removes the selected DB plus `-wal` and `-shm` sidecar files.
- Reset utility supports optional backups and is covered by pytest.
- Added `docs/mvp_demo_script.md`.
- Added `docs/mvp_acceptance_checklist.md`.
- Rewrote `README.md` around the current round11 handoff state.
- Added round11 planning docs.

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No LLM, embeddings, vector database, or LLM reranking introduced in round11.

## 2026-06-01 round12_offline_agent_report_generation

Goal:
```text
Add offline candidate Agent report generation for engineer review without live
LLM calls, real equipment integration, or final safety-review delegation.
```

Completed:
- Added SQLite `candidate_reports` runtime table.
- Added deterministic local generator `deterministic_local_v1`.
- Added API:
  - `GET /api/events/{event_id}/candidate-reports`
  - `POST /api/events/{event_id}/candidate-report`
- Candidate reports include title, summary, evidence references, missing
  information, safety notes, `draft` status, and source report linkage.
- Candidate generation uses frozen event/report/evidence plus SQLite similar
  cases as review context.
- Candidate generation appends `candidate_report_generated` timeline entries.
- Frontend adds a `Candidate` tab with generation and read-only draft display.
- Tests cover schema initialization, generation, unknown event 404, evidence
  references, timeline logging, fixture non-write behavior, and reset
  compatibility.

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No live LLM or external model API by default.
- LLM/Agent output does not participate in deterministic anomaly detection or
  final safety review.
- Candidate reports do not replace frozen reports or engineer review.

## 2026-06-01 round13_candidate_report_review_workflow

Goal:
```text
Add a small engineer-owned review workflow for candidate reports generated in
round12.
```

Completed:
- Added API:
  - `PATCH /api/candidate-reports/{candidate_report_id}`
- Added legal candidate status transitions:
  - `draft -> reviewed`
  - `draft -> rejected`
- Added timeline events:
  - `candidate_report_reviewed`
  - `candidate_report_rejected`
- Frontend Candidate tab now shows `Mark reviewed` and `Reject draft` actions
  for draft candidate reports.
- Tests cover reviewed/rejected updates, unknown candidate `404`, illegal
  transition `400`, timeline logging, and fixture non-write behavior.

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No live LLM or external model API.
- Candidate review status is human workflow metadata only; it does not replace
  frozen reports or final safety review.

## 2026-06-01 round14_candidate_report_markdown_export

Goal:
```text
Add read-only Markdown export for persisted candidate reports before live
provider boundary design.
```

Completed:
- Added API:
  - `GET /api/candidate-reports/{candidate_report_id}/markdown`
- Markdown export includes candidate metadata, summary, evidence references,
  missing information, and safety notes.
- Export returns a `text/markdown` attachment and `404` for unknown candidate
  reports.
- Frontend Candidate tab now shows `Download Markdown` for each candidate
  report.
- Tests cover export content, response headers, unknown candidate `404`, and
  fixture non-write behavior.

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No live LLM or external model API.
- Candidate Markdown export is review-support material only; it does not
  replace frozen reports, engineer review, or final safety review.

## 2026-06-01 round15_live_provider_boundary_design

Goal:
```text
Design the optional live provider boundary without implementing provider calls.
```

Completed:
- Added `docs/superpowers/specs/2026-06-01-round15-live-provider-boundary-design.md`.
- Defined provider interface, configuration draft, audit design, validation
  gates, deterministic fallback behavior, frontend display expectations, and
  fake-provider-first testing strategy.
- Kept `deterministic_local_v1` as the default candidate generator.
- Kept the existing candidate report endpoint as the stable API surface.

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No real live provider adapter.
- No live LLM or external model API call.

## 2026-06-01 round16_live_provider_boundary_implementation_plan

Goal:
```text
Write the implementation plan for the live provider boundary, still without
connecting a real provider.
```

Completed:
- Added `docs/superpowers/plans/2026-06-01-round16-live-provider-boundary-implementation.md`.
- Planned provider interface, environment configuration parser, fake success
  and fake failure adapters, SQLite audit table, provider output validation,
  deterministic fallback, additive API metadata, frontend metadata display, and
  fixture hash verification.
- Specified that the first implementation round after the plan must use fake
  provider adapters only.

Safety boundary preserved:
- Documentation-only planning round.
- No business code changed.
- No real provider adapter added.
- No network calls, secrets, credentials, provider SDKs, or prompt/response
  retention behavior added.

## 2026-06-01 round17_mvp_final_handoff_and_closeout

Goal:
```text
Close the MVP after the local offline engineer-review loop and live-provider
boundary planning are documented.
```

Completed:
- Added `docs/round17_mvp_final_handoff_and_closeout.md`.
- Updated README, API contract, migration log, acceptance checklist, demo
  script, safety boundaries, and FAQ with the MVP endpoint and Phase 2 split.
- Preserved the final verification baseline:
  - `pytest -q`: 27 passed.
  - `node --check backend\app\static\app.js`: passed.
  - fixture feedback SHA256:
    `F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48`.

Closeout decision:
```text
MVP ends after round17.
Real live-provider adapters move to Phase 2.
```

Safety boundary preserved:
- No real CNC/PLC/SCADA integration.
- No automatic shutdown.
- No automatic machining-parameter changes.
- No OPC-UA/MQTT.
- No MES/ERP/CMMS.
- No complex work-order or permission system.
- No LangGraph.
- No real live provider adapter.
- No LLM/Agent participation in deterministic anomaly detection or final
  safety review.

## 2026-06-01 phase2_1_fake_provider_boundary

Goal:
```text
Start Phase 2 as a provider-gated cognitive assistant prototype with fake
provider adapters only.
```

Completed:
- Created an independent `industrial-cognitive-phase2` project from the MVP
  shape without modifying `industrial-cognitive-mvp`.
- Added `backend/app/services/candidate_provider.py` with provider interface,
  configuration parsing, fake success/failure adapters, validation gates, and
  fingerprinting.
- Added SQLite `candidate_provider_runs` audit table.
- Added candidate report provider metadata:
  `provider_mode`, `provider_status`, `fallback_used`, `provider_audit_id`.
- Added deterministic fallback for live-disabled and fake-provider failure
  paths.
- Added tests proving live-disabled mode does not call the fake provider.

Safety boundary preserved:
- No real provider adapter.
- No provider SDKs, API keys, credentials, or network model calls.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output can only create draft candidate review-support material.

## 2026-06-01 phase2_2_audit_visibility_and_readiness

Goal:
```text
Make fake-provider status and audit provenance visible through API and frontend
without adding any real provider adapter.
```

Completed:
- Added `GET /api/provider/status`.
- Added `GET /api/events/{event_id}/provider-runs`.
- Added `GET /api/candidate-reports/{candidate_report_id}/provider-run`.
- Added sanitized provider-run DTOs that expose fingerprints and status
  metadata, not raw requests, raw responses, API keys, authorization headers, or
  secrets.
- Updated the Candidate tab to show provider readiness and event provider audit
  runs.
- Saved the Phase 2 roadmap in `docs/phase2_roadmap.md`.

Safety boundary preserved:
- No real provider adapter.
- No provider SDKs, API keys, credentials, or network model calls.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_3_real_provider_adapter_design

Goal:
```text
Design the future real provider adapter boundary without implementing a real
adapter, adding provider SDKs, configuring API keys, or making network model
calls.
```

Completed:
- Added
  `docs/superpowers/specs/2026-06-02-phase2-3-real-provider-adapter-design.md`.
- Documented secret handling outside the repository.
- Documented default prompt/response retention policy: do not persist raw
  prompts or raw provider responses.
- Documented redaction rules, timeout/retry/rate-limit policy, failure taxonomy,
  audit requirements, validation requirements, frontend wording, and Phase 2.4
  entry gate.
- Updated `docs/phase2_roadmap.md` and `README.md`.

Safety boundary preserved:
- Design-only round.
- No real provider adapter.
- No provider SDKs, API keys, credentials, or network model calls.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_4_first_real_provider_adapter_plan

Goal:
```text
Write the approval-gated implementation plan for the first real provider
adapter without implementing the adapter.
```

Completed:
- Added
  `docs/superpowers/plans/2026-06-02-phase2-4-first-real-provider-adapter.md`.
- Updated `docs/phase2_roadmap.md` and `README.md`.
- Defined `docs/phase2_4_approval_record.md` as the required gate before any
  real provider implementation begins.

Safety boundary preserved:
- Planning-only round.
- No real provider adapter implemented.
- No provider SDKs, API keys, credentials, or network model calls.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_4_first_real_provider_adapter

Goal:
```text
Implement the first approval-gated real provider adapter using the PoC-derived
DeepSeek Anthropic-compatible configuration, without checked-in secrets or
default network model calls in tests.
```

Completed:
- Updated `docs/phase2_4_approval_record.md` with the approved provider,
  model, base URL, secret source, timeout, fallback, and manual smoke-test
  policy.
- Added `real_provider_v1` behind the existing `CandidateReportProvider`
  boundary.
- Added an injectable Anthropic-compatible transport and mocked-transport tests.
- Added missing-secret, timeout, invalid-response, disabled-mode, sanitized
  audit, and mocked-success coverage.
- Preserved deterministic fallback and fake-provider behavior.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Manual live smoke testing remains separately gated.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_5_manual_live_smoke_readiness

Goal:
```text
Add manual live smoke readiness and a single-event explicit smoke path without
making default candidate generation call the real provider transport.
```

Completed:
- Added Phase 2.5 readiness fields to `GET /api/provider/status`:
  `adapter_available`, `live_mode_enabled`, `secret_present`,
  `base_url_present`, `model_present`, `manual_smoke_flag_enabled`,
  `network_call_allowed`, and `readiness_blockers`.
- Added `POST /api/events/{event_id}/provider-smoke-test` for explicit
  operator-controlled smoke attempts.
- Kept `POST /api/events/{event_id}/candidate-report` separated from
  `real_provider_v1` live transport. When configured for the real provider, it
  records `manual_live_smoke_disabled` and uses deterministic fallback when
  fallback is configured.
- Tightened Phase 2 real-provider secret source to
  `INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY` and compatible `DEEPSEEK_API_KEY`.
- Added tests for readiness flags, missing readiness reasons, explicit endpoint
  gating, manual flag disabled fallback, mocked smoke success, and unknown
  event `404`.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Manual smoke output remains a draft candidate report only.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_6_manual_live_smoke_operator_console

Goal:
```text
Expose Phase 2.5 readiness and the explicit manual smoke path in the local
operator UI without expanding production or equipment-control scope.
```

Completed:
- Candidate tab now renders readiness pills for adapter availability, live
  mode, secret presence, base URL, model, manual flag, and network allowance.
- Candidate tab shows readiness blockers from `GET /api/provider/status`.
- Added a `Manual smoke` button wired to
  `POST /api/events/{event_id}/provider-smoke-test`.
- The button is disabled unless `network_call_allowed=true`.
- Added operator confirmation before the smoke request. The confirmation states
  that smoke creates one draft candidate only, does not control equipment, and
  does not store raw prompts, raw responses, API keys, or Authorization headers.
- Added a static frontend regression test for the Phase 2.6 operator controls.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Manual smoke output remains a draft candidate report only.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_7_provider_audit_query_and_failure_analysis

Goal:
```text
Enhance provider audit query and failure analysis without exposing raw provider
payloads, secrets, or production integration behavior.
```

Completed:
- Added optional filters to `GET /api/events/{event_id}/provider-runs`:
  `status`, `error_code`, `provider_name`, and `limit`.
- Added sanitized Markdown export:
  `GET /api/events/{event_id}/provider-runs/markdown`.
- Reused the same filters for JSON and Markdown export.
- Candidate tab now shows provider audit filter controls.
- Candidate tab shows provider failure classification labels derived from
  sanitized `status` and `error_code`.
- Candidate tab provides a sanitized audit Markdown download link for the
  selected event and filters.
- Added tests for filter behavior, Markdown sanitization, and frontend contract.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Provider audit export remains metadata/fingerprint-only.
- Default pytest verification makes no real network model call.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_8_candidate_review_loop_and_audit_export

Goal:
```text
Strengthen the human candidate draft review loop and record sanitized candidate
Markdown export summaries without expanding provider execution or industrial
control scope.
```

Completed:
- Added engineer-owned quality review fields to candidate reports:
  `quality_usefulness`, `evidence_alignment`, `missing_or_wrong_points`,
  `engineer_notes`, and `reviewed_at`.
- Kept legal candidate status transitions limited to:
  - `draft -> reviewed`
  - `draft -> rejected`
- Added runtime SQLite `candidate_export_records` for sanitized Markdown export
  summaries.
- Candidate Markdown export now includes an engineer candidate review section.
- Candidate tab now exposes compact quality review controls and export
  summaries.
- Added tests for review metadata, export audit records, Markdown sanitization,
  and frontend controls.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Candidate export audit records store metadata only.
- Candidate quality review does not change event review state, case status,
  deterministic anomaly detection, final safety review, equipment state, or
  machining parameters.
- Default pytest verification makes no real network model call.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_9_manual_smoke_governance_and_regression

Goal:
```text
Harden manual smoke governance and provider regression coverage without adding
retries, production integration, or industrial control behavior.
```

Completed:
- Added `trigger_source` to provider audit rows.
- Marked normal candidate generation audit rows as `candidate_report`.
- Marked explicit manual smoke audit rows as `manual_smoke`.
- Added one-attempt-per-event manual smoke limit in the runtime SQLite database.
- Repeated manual smoke requests now return `429` before provider transport is
  called.
- Candidate tab displays provider audit source and the manual smoke limit.
- Added regression documentation for readiness, manual smoke, fallback, audit
  query, audit export, and no-retry behavior.
- Added tests proving repeated smoke is blocked before transport and normal
  candidate fallback does not consume the manual smoke limit.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Provider audit remains sanitized metadata/fingerprint-only.
- Default pytest verification makes no real network model call.
- No automatic retry loop was introduced.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase2_10_final_handoff_and_delivery_package

Goal:
```text
Close Phase 2 with a complete delivery package, final verification record,
provider runbook, local demo script, and Phase 3 entry questions without
implementing Phase 3.
```

Completed:
- Added the Phase 2.10 final handoff record.
- Added the provider runbook.
- Added the Phase 2 local demo script.
- Added Phase 3 entry questions as planning input only.
- Updated README, API contract, roadmap, acceptance checklist, safety
  boundaries, and migration log with Phase 2.10 closeout references.
- Added a documentation regression test for the Phase 2.10 delivery package.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 2.10 adds no provider execution path, API behavior, frontend feature,
  retry loop, or Phase 3 implementation.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase3_1_release_and_operations_readiness

Goal:
```text
Start Phase 3.1 with release and operations readiness planning without adding
runtime, provider, frontend, industrial integration, or production-control
capability.
```

Completed:
- Added `docs/phase3_1_release_and_operations_readiness.md`.
- Added `docs/phase3_1_1_release_readiness_checklist.md`.
- Added `docs/phase3_1_2_operations_runbook_closeout.md`.
- Added `docs/phase3_1_3_release_candidate_evidence_package.md`.
- Recorded `v0.2.0-phase2-complete` as the Phase 3.1 release baseline.
- Documented release governance, operations governance, verification
  governance, audit/evidence governance, acceptance criteria, and deferred
  decisions.
- Updated README, Phase 2.10 handoff, provider runbook, Phase 3 entry
  questions, Phase 2 roadmap, and safety boundaries with Phase 3.1 references.
- Added documentation regression coverage for the Phase 3.1 planning-only
  boundary.
- Recorded Phase 3.1 closeout evidence: `pytest -q` 67 passed with one
  Starlette deprecation warning, JavaScript syntax check passed, fixture hash
  matched, and the sensitive-information scan found no real secret pattern.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.1 adds no provider execution path, API behavior, frontend feature,
  retry loop, work-order behavior, permission system, industrial connector, or
  production-control behavior.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase3_2_governance_decision_pack

Goal:
```text
Complete a Phase 3.2 governance decision package without adding provider,
runtime, frontend, industrial integration, retry, work-order, permission, or
production-control capability.
```

Completed:
- Added `docs/phase3_2_1_provider_approval_and_ownership.md`.
- Added `docs/phase3_2_2_audit_security_and_retention_policy.md`.
- Added `docs/phase3_2_3_provider_operations_policy.md`.
- Added `docs/phase3_2_entry_questions_resolution_matrix.md`.
- Updated README, Phase 2.10 handoff, Phase 2 roadmap, Phase 3 entry questions,
  provider runbook, Phase 3.1 readiness record, safety boundaries, and migration
  log with Phase 3.2 references.
- Added documentation regression coverage for approval/ownership, audit
  retention, provider operations, and entry-question classification.
- Recorded Phase 3.2 closeout evidence: `pytest -q` 71 passed with one
  Starlette deprecation warning, JavaScript syntax check passed, fixture hash
  matched, and the sensitive-information scan found no real secret pattern.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.2 adds no provider execution path, API behavior, frontend feature,
  retry loop, work-order behavior, permission system, industrial connector, or
  production-control behavior.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase3_3_governance_gate_automation

Goal:
```text
Turn Phase 3.2 governance decisions into a lightweight local gate without
adding provider, runtime, frontend, industrial integration, retry, work-order,
permission, or production-control capability.
```

Completed:
- Added `docs/phase3_3_1_approval_record_template.md`.
- Added `docs/templates/phase3_approval_record_template.md`.
- Added `scripts/phase3_governance_gate_check.py`.
- Added `tests/test_phase3_governance_gate.py`.
- Added approval record fixtures under
  `tests/fixtures/phase3_approval_records/`.
- Added `docs/phase3_3_governance_gate_automation.md`.
- Updated README, Phase 2 roadmap, Phase 3.2 matrix, provider runbook, safety
  boundaries, and migration log with Phase 3.3 references.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.3 adds no provider execution path, API behavior, frontend feature,
  retry loop, background provider call, work-order behavior, permission system,
  industrial connector, or production-control behavior.
- Passing the local governance gate does not approve provider expansion or
  industrial-system access.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase3_4_governance_evidence_and_drift_detection

Goal:
```text
Add local governance evidence manifests and documentation drift detection
without adding provider, runtime, frontend, industrial integration, retry,
work-order, permission, or production-control capability.
```

Completed:
- Added `docs/phase3_4_1_governance_evidence_manifest.md`.
- Added `docs/templates/phase3_governance_evidence_manifest_template.md`.
- Added `docs/phase3_4_governance_evidence_and_drift_detection.md`.
- Extended `scripts/phase3_governance_gate_check.py` with `--scan-doc` and
  `--scan-docs`.
- Added drift fixtures under `tests/fixtures/phase3_governance_drift/`.
- Updated README, Phase 2 roadmap, release readiness checklist, provider
  runbook, Phase 3.3 handoff, safety boundaries, and migration log with Phase
  3.4 references.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.4 adds no provider execution path, API behavior, frontend feature,
  retry loop, background provider call, work-order behavior, permission system,
  industrial connector, or production-control behavior.
- Passing the local drift scan does not approve provider expansion or
  industrial-system access.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-02 phase3_5_release_evidence_snapshot_automation

Goal:
```text
Add local release evidence snapshot automation without adding provider,
runtime, frontend, industrial integration, retry, work-order, permission, or
production-control capability.
```

Completed:
- Added `docs/phase3_5_1_release_evidence_snapshot_schema.md`.
- Added `docs/templates/phase3_release_evidence_snapshot_template.json`.
- Added `docs/phase3_5_release_evidence_snapshot_automation.md`.
- Added `scripts/phase3_release_evidence_snapshot.py`.
- Added `tests/test_phase3_release_evidence_snapshot.py`.
- Added snapshot fixtures under `tests/fixtures/phase3_release_evidence/`.
- Updated README, Phase 2 roadmap, release readiness checklist, Phase 3.4
  handoff, provider runbook, safety boundaries, and migration log with Phase
  3.5 references.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.5 adds no provider execution path, API behavior, frontend feature,
  retry loop, background provider call, work-order behavior, permission system,
  industrial connector, or production-control behavior.
- Generating the snapshot does not approve provider expansion or
  industrial-system access.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-03 phase3_6_release_evidence_closeout

Goal:
```text
Close the Phase 3 release evidence loop with a generated local evidence
snapshot, a human-readable closeout record, and documented verification results
without adding provider, runtime, frontend, industrial integration, retry,
work-order, permission, or production-control capability.
```

Completed:
- Added `docs/phase3_6_release_evidence_closeout.md`.
- Added generated snapshot artifact
  `docs/phase3_6_release_evidence_snapshot.json`.
- Added `tests/test_phase3_release_evidence_closeout.py`.
- Updated README, Phase 2 roadmap, release readiness checklist, Phase 3.5
  handoff, provider runbook, safety boundaries, and migration log with Phase
  3.6 references.
- Recorded generated snapshot evidence for governance gate, documentation
  drift scan, fixture feedback hash, Git HEAD, working tree status,
  verification command references, rollback target, and persistent boundary.

Verification:
- Focused Phase 3.6/3.5/gate tests: `18 passed`.
- Full pytest verification: `89 passed, 1 warning`.
- JavaScript syntax check passed.
- Fixture feedback SHA256 matched
  `F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48`.
- Sensitive-information scan had no matches; `rg` returned exit code 1 with
  no output.
- Governance gate printed `PASS phase3 governance gate`.
- Documentation drift scan JSON reported `"passed": true`.
- Snapshot CLI printed valid JSON with
  `default_tests_call_real_provider=false`.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.6 adds no provider execution path, API behavior, frontend feature,
  retry loop, background provider call, work-order behavior, permission system,
  industrial connector, or production-control behavior.
- Completing the closeout does not approve provider expansion or
  industrial-system access.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-03 phase3_7_deferred_decisions_register

Goal:
```text
Create a Phase 3.7 deferred decisions register from Phase 3 entry questions
and the Phase 3.2 resolution matrix without adding runtime, provider, frontend,
industrial integration, retry, work-order, permission, or production-control
capability.
```

Completed:
- Added `docs/phase3_7_deferred_decisions_register.md`.
- Added `tests/test_phase3_deferred_decisions_register.py`.
- Added
  `docs/superpowers/plans/2026-06-03-phase3-7-deferred-decisions-register.md`.
- Updated README, Phase 2 roadmap, Phase 3 entry questions, Phase 3.2 matrix,
  release readiness checklist, provider runbook, safety boundaries, and
  migration log with Phase 3.7 references.
- Classified retries, rate limits, provider security, prompt/response
  retention, metadata retention, dashboard metrics, roles and permissions,
  work-order boundary, MES/ERP/CMMS boundary, OPC-UA/MQTT boundary,
  CNC/PLC/SCADA boundary, real provider expansion boundary, production safety
  proof boundary, and Phase 4 entry criteria.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.7 adds no provider execution path, API behavior, frontend feature,
  retry loop, background provider call, work-order behavior, permission system,
  industrial connector, or production-control behavior.
- Deferred decision does not equal approval.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-03 phase3_8_final_handoff_and_workspace_naming_cleanup

Goal:
```text
Close Phase 3 with a final governance/readiness handoff and a future workspace
naming cleanup plan without adding runtime, provider, frontend, industrial
integration, retry, work-order, permission, production-control, or directory
rename behavior.
```

Completed:
- Added `docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md`.
- Added `tests/test_phase3_final_handoff.py`.
- Added
  `docs/superpowers/plans/2026-06-03-phase3-8-final-handoff-and-workspace-naming-cleanup.md`.
- Updated README, Phase 2 roadmap, Phase 3.7 register, provider runbook,
  safety boundaries, and migration log with Phase 3.8 references.
- Recorded what Phase 3 proved, what Phase 3 did not prove, Phase 4 entry
  criteria, and the future cleanup plan for the historical
  `industrial-cognitive-phase2` directory naming debt.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.8 adds no provider execution path, API behavior, frontend feature,
  retry loop, background provider call, work-order behavior, permission system,
  industrial connector, directory rename, or production-control behavior.
- Phase 3.8 is not an approval record and not a production safety proof.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-03 phase3_9_workspace_naming_cleanup

Goal:
```text
Perform the actual workspace directory rename from industrial-cognitive-phase2
to industrial-cognitive-system after Phase 3 closeout and before Phase 4
planning, without changing runtime, provider, frontend, API, industrial
integration, retry, work-order, permission, or production-control behavior.
```

Completed:
- Added `docs/phase3_9_workspace_naming_cleanup.md`.
- Added `tests/test_phase3_workspace_naming_cleanup.py`.
- Added
  `docs/superpowers/plans/2026-06-03-phase3-9-workspace-naming-cleanup.md`.
- Renamed the tracked workspace directory with:
  `git mv industrial-cognitive-phase2 industrial-cognitive-system`.
- Updated active README, Phase 2 roadmap, Phase 3.8 handoff, provider runbook,
  safety boundaries, and migration log references for
  `industrial-cognitive-system`.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Phase 3.9 adds no provider execution path, API behavior, frontend feature,
  retry loop, background provider call, work-order behavior, permission system,
  industrial connector, runtime database behavior, or production-control
  behavior.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.

## 2026-06-04 phase3_standalone_public_package

Goal:
```text
Package the completed Phase 3 prototype, governance evidence, handoff records,
customer usage guide, and customer presentation script as a standalone public
project named industrial-cognitive-phase3.
```

Completed:
- Created standalone project directory `D:\crewAI\industrial-cognitive-phase3`.
- Copied the runnable prototype baseline, Phase 3 governance documents,
  fixtures, tests, scripts, and customer-facing Phase 3 materials.
- Removed Phase 4.0 kickoff files from the standalone Phase 3 package.
- Updated active README, roadmap, provider runbook, safety boundaries, and this
  migration log to use the standalone package name.

Safety boundary preserved:
- No checked-in API keys, authorization headers, raw prompts, or raw provider
  responses.
- Default pytest verification makes no real network model call.
- Standalone packaging adds no provider execution path, API behavior, frontend
  feature, retry loop, background provider call, work-order behavior,
  permission system, industrial connector, runtime database behavior, or
  production-control behavior.
- Deferred decision does not equal approval.
- Release evidence is not provider security proof or production safety proof.
- No CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, automatic shutdown, automatic
  machining-parameter changes, complex work orders, complex permissions, or
  LangGraph.
- Provider output remains draft candidate review-support material only.
