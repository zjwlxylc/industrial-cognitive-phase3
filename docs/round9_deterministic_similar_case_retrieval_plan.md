# round9_deterministic_similar_case_retrieval_plan

## 1. Background

round7 added persistent engineer review state, feedback, and timeline records in SQLite.

round8 added a lightweight human-curated case base:

- `case_base_entries` is stored in `data/review_state.db`.
- Engineers can create a case draft from a reviewed event.
- Case drafts are generated deterministically from frozen fixture event/report data plus SQLite review state and feedback.
- The frontend has a `Cases` tab and a `Create case draft` action.

The next useful step is to let the MVP reuse these curated cases during event review, without introducing vector search, live LLM calls, or a full knowledge-management system.

## 2. Task

Task name:

```text
round9_deterministic_similar_case_retrieval
```

Goal:

```text
Use the existing lightweight case base to show deterministic similar-case matches for the selected event.
```

The feature should remain a single-machine MVP feature using:

```text
FastAPI + SQLite + static frontend
```

## 3. Core Principle

round9 should reuse only engineer-curated case entries and deterministic matching logic.

Do not use:

- vector embeddings,
- live LLM calls,
- automatic case conclusions,
- automatic safety review,
- automatic work-order creation,
- real equipment integrations.

The similar-case result is review support only. It must not control CNC/PLC/SCADA, issue shutdown commands, or modify machining parameters.

## 4. Recommended Scope

### 4.1 Close round8 before adding round9

Before implementing round9, first verify the current round8 state:

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
```

Expected current baseline:

```text
8 passed
node --check passes
```

If browser automation is unstable, verify the case workflow with API calls and one browser page-load check. Do not block on screenshot capture if CDP screenshot or click transport times out.

### 4.2 Add deterministic similarity scoring

Add a small scoring function that compares the selected event with existing case entries.

Suggested scoring signals:

```text
+50 same anomaly_type
+20 same component_id
+10 same machine_id
+10 active case_status
+5 matching review_status if useful
```

Keep scoring explainable. Return both score and reasons.

Out of scope for round9:

- NLP semantic matching,
- embeddings,
- vector database,
- LLM reranking,
- cross-machine normalization,
- automatic recommendation of final actions.

### 4.3 Add similar-case API

Suggested API:

```text
GET /api/events/{event_id}/similar-cases
```

Suggested response item fields:

```text
case_id
source_event_id
title
anomaly_type
machine_id
component_id
case_status
score
match_reasons
confirmed_cause
final_action
updated_at
```

Behavior:

- Return `404` if `event_id` does not exist.
- Return an empty list if there are no case entries.
- Exclude cases whose `source_event_id` is the same as the selected event unless explicitly useful for smoke testing.
- Prefer `active` cases over `draft` cases when scores tie.
- Keep ordering deterministic.

### 4.4 Add frontend display

Minimal UI:

- Add a `Similar cases` section in the `Cases` tab or selected event detail area.
- Show score, match reasons, case title, confirmed cause, final action, and source event.
- Keep it read-only in round9; editing remains in the existing case workflow.

Do not redesign the whole UI.

## 5. Suggested Files

Likely files to touch:

```text
backend/app/schemas/review_state.py
backend/app/services/review_state_service.py
backend/app/api/routes_cases.py
backend/app/static/app.js
backend/app/static/index.html
backend/app/static/styles.css
tests/test_mvp_api.py
docs/api_contract.md
docs/migration_log.md
```

Avoid touching fixture files except to read them.

## 6. Suggested Tests

Add tests before implementation:

- `GET /api/events/{event_id}/similar-cases` returns `200`.
- Similar cases are ranked by deterministic score.
- Match reasons explain the score.
- Same-source case is excluded from the selected event result.
- Unknown event returns `404`.
- Fixture files are not modified.

## 7. Acceptance Criteria

round9 is complete when:

- Similar-case API exists and is deterministic.
- Tests cover ranking, reasons, empty results, unknown event, and fixture non-write behavior.
- Frontend can show similar cases for a selected event.
- No live LLM, embeddings, vector database, real equipment integration, or work-order system is introduced.
- `pytest -q` passes.
- `node --check backend/app/static/app.js` passes.
- Browser or API-based end-to-end verification confirms the workflow.

## 8. Future Sequence

After round9:

```text
round10_review_workflow_refinement
```

Possible round10 scope:

- better case editing UX,
- explicit reopen-review action,
- case activation/archive workflow,
- only then evaluate whether LangGraph interrupt/resume is worth introducing.
