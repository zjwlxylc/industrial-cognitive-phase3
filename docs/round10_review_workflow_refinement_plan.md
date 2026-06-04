# round10_review_workflow_refinement_plan

## 1. Background

round7 added persistent review state and timeline records in SQLite.
round8 added lightweight case draft creation and case update APIs.
round9 added deterministic similar-case retrieval from `case_base_entries`.

The MVP can now review events, save engineer feedback, create case drafts, and reuse curated cases. The next useful step is to refine the human review workflow without expanding into equipment control, work orders, permissions, or orchestration frameworks.

## 2. Task

Task name:

```text
round10_review_workflow_refinement
```

Goal:

```text
Make the existing review workstation easier to correct and maintain by adding an explicit reopen-review action and frontend case editing controls.
```

This remains a single-machine MVP feature using:

```text
FastAPI + SQLite + static frontend
```

## 3. Scope

### 3.1 Add explicit reopen review

Add a review action:

```text
reopen_review -> viewed
```

Allowed transitions:

```text
confirmed -> viewed
rejected -> viewed
archived -> viewed
```

The action should append a timeline entry with an event type such as:

```text
review_reopened
```

It should remain an engineer-owned workflow correction, not an automatic reassessment.

### 3.2 Add frontend case editing

The existing API already supports:

```text
PATCH /api/cases/{case_id}
```

Expose that capability in the `Cases` tab with compact controls for:

```text
title
confirmed_cause
final_action
applicability_notes
case_status
```

Keep the UI operational and small. Do not build a knowledge-management product.

### 3.3 Keep similar cases read-only

The `Similar cases` section remains read-only in round10. Editing applies only to entries in the `Case base` section.

## 4. Out of Scope

Do not add:

- real CNC/PLC/SCADA integration,
- automatic shutdown,
- automatic machining-parameter changes,
- OPC-UA/MQTT,
- MES/ERP/CMMS,
- complex work orders,
- complex permissions,
- LangGraph,
- LLM reranking,
- embeddings or vector databases.

## 5. Files

Likely files to touch:

```text
backend/app/schemas/review_state.py
backend/app/services/review_state_service.py
backend/app/static/app.js
backend/app/static/styles.css
tests/test_mvp_api.py
docs/api_contract.md
docs/migration_log.md
```

## 6. Acceptance Criteria

round10 is complete when:

- `POST /api/events/{event_id}/review-actions` accepts `reopen_review`.
- `confirmed`, `rejected`, and `archived` events can be reopened to `viewed`.
- Reopen attempts from invalid states return `400`.
- Timeline records include `review_reopened`.
- The frontend shows a reopen action when legal.
- The frontend `Cases` tab can edit case fields and status through the existing PATCH API.
- Similar cases remain read-only.
- Fixtures under `fixtures/current_snapshot/` remain read-only runtime inputs.
- `pytest -q` passes.
- `node --check backend\app\static\app.js` passes.
- Browser or API-based verification confirms the workflow.
