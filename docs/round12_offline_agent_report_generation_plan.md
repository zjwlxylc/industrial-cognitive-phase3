# round12_offline_agent_report_generation_plan

## 1. Background

After round11, the MVP is a local engineer review workstation with frozen
fixtures, SQLite runtime review state, human feedback, case drafts, deterministic
similar-case retrieval, and reset/handoff docs.

The FAQ guidance after round11 says LLM/Agent capability should return only as a
cognitive support layer: organizing evidence, drafting review material, and
highlighting missing information. It must not participate in deterministic
anomaly detection, final safety review, or equipment control.

## 2. Goal

Add offline candidate Agent report generation:

```text
round12_offline_agent_report_generation
```

The generated artifact is a candidate draft for engineer review. It is not a
replacement for the frozen report and is not a safety decision.

## 3. Scope

Implemented scope:

- Add a SQLite `candidate_reports` runtime table.
- Add `CandidateReportDTO`.
- Add deterministic local generator `deterministic_local_v1`.
- Add APIs:
  - `GET /api/events/{event_id}/candidate-reports`
  - `POST /api/events/{event_id}/candidate-report`
- Generate candidate fields:
  - `candidate_report_id`
  - `event_id`
  - `source_report_id`
  - `generator_name`
  - `title`
  - `summary`
  - `evidence_refs`
  - `missing_information`
  - `safety_notes`
  - `candidate_status`
  - `created_at`
- Append `candidate_report_generated` to the event timeline.
- Add a frontend `Candidate` tab.
- Add tests for schema, generation, 404 behavior, evidence references, timeline
  logging, fixture non-write behavior, and reset compatibility.

## 4. Generation Rules

The default generator is deterministic and local:

1. Load the selected frozen event.
2. Load the frozen source report and evidence references.
3. Load deterministic similar cases from the SQLite case base.
4. Compose a draft title and summary from event identity, frozen report summary,
   primary observation, likely causes, suggested checks, and similar case titles.
5. Copy missing information from the frozen report, limited to a short review
   list.
6. Add fixed safety notes that mark the result as candidate-only material.
7. Persist the result as `candidate_status = draft`.

The generator does not call a live LLM, external model API, embeddings, vector
database, or reranker.

## 5. Out of Scope

Do not add:

- real CNC/PLC/SCADA integration,
- automatic shutdown,
- automatic machining-parameter changes,
- OPC-UA/MQTT,
- MES/ERP/CMMS,
- complex work orders,
- complex permissions,
- LangGraph,
- live LLM calls by default,
- LLM involvement in deterministic anomaly detection,
- LLM involvement in final safety review.

## 6. Acceptance Criteria

round12 is complete when:

- `pytest -q` passes.
- `node --check backend\app\static\app.js` passes.
- Candidate report APIs work for a known event.
- Unknown events return `404`.
- Generated candidates reference evidence IDs.
- Timeline includes `candidate_report_generated`.
- Fixture files under `fixtures/current_snapshot/` remain unchanged.
- Resetting SQLite runtime state does not break candidate generation.
