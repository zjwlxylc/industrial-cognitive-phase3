# round8_review_workflow_and_case_learning_plan

## 1. Background

round7 has upgraded `industrial-cognitive-mvp/` from a read-only fixture review UI into a small persistent review workstation:

- `fixtures/current_snapshot/` remains the frozen diagnostic input.
- Runtime review state, feedback, and timeline records are stored in `data/review_state.db`.
- Engineers can move events through explicit review states.
- Feedback submission is separated from review state transitions.

The next useful step is not a larger UI redesign or a real equipment integration. The most valuable continuation is to let confirmed review outcomes become reusable engineering cases.

## 2. Task

Task name:

```text
round8_review_workflow_and_case_learning
```

Goal:

```text
Turn engineer-reviewed events into lightweight case drafts that can be edited, listed, and reused later as a human-curated case base.
```

This remains a single-machine MVP feature using:

```text
FastAPI + SQLite + static frontend
```

## 3. Core Principle

round8 should preserve the same safety boundary as round7:

- Do not connect to real CNC/PLC/SCADA.
- Do not perform automatic shutdown.
- Do not automatically modify machining parameters.
- Do not connect OPC-UA/MQTT.
- Do not connect MES/ERP/CMMS.
- Do not introduce a complex work-order system.
- Do not introduce a complex permission system.
- Do not introduce LangGraph yet.
- Do not let LLM participate in deterministic anomaly detection or final safety review.

The case base is for review support and knowledge reuse only. It must not become an automatic control or automatic safety decision mechanism.

## 4. What round8 Should Do

### 4.1 Add a lightweight case base

Add a SQLite table in the existing runtime database:

```text
data/review_state.db
```

Suggested table:

```sql
CREATE TABLE case_base_entries (
  case_id TEXT PRIMARY KEY,
  source_event_id TEXT NOT NULL,
  source_report_id TEXT NOT NULL,
  anomaly_type TEXT NOT NULL,
  machine_id TEXT NOT NULL,
  component_id TEXT NOT NULL,
  review_status TEXT NOT NULL,
  title TEXT NOT NULL,
  symptom_summary TEXT NOT NULL,
  confirmed_cause TEXT,
  final_action TEXT,
  evidence_refs TEXT NOT NULL,
  applicability_notes TEXT,
  case_status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
```

`evidence_refs` can be stored as JSON text for round8 to keep the implementation small.

Suggested `case_status` values:

```text
draft
active
archived
```

### 4.2 Generate a case draft from reviewed event data

The engineer should explicitly click a button to generate a case draft.

The draft should combine:

- Event identity and anomaly type from fixture event data.
- Report identity and evidence references from fixture report data.
- Latest review state from SQLite.
- Latest engineer feedback from SQLite.

Draft generation should be deterministic. Do not call a live LLM.

### 4.3 Prevent accidental duplicate default drafts

For round8, one source event should have at most one default case draft.

If a case already exists for an event, the API should reject duplicate generation with a clear error. Versioned cases can be considered later, but they are out of scope for round8.

### 4.4 Add case APIs

Suggested new API:

```text
GET  /api/cases
GET  /api/cases/{case_id}
POST /api/events/{event_id}/case-draft
PATCH /api/cases/{case_id}
```

Behavior:

- `GET /api/cases` lists case entries.
- `GET /api/cases/{case_id}` returns one case.
- `POST /api/events/{event_id}/case-draft` creates a deterministic draft from the selected event, report, review state, and feedback.
- `PATCH /api/cases/{case_id}` lets the engineer edit human-owned fields such as title, confirmed cause, final action, applicability notes, and case status.

### 4.5 Add frontend case workflow

Minimal UI additions:

- In the selected event detail area, add a `Create case draft` action.
- Add a `Cases` tab or panel.
- Show case list with case status, anomaly type, source event, title, and updated time.
- Show case detail with editable fields.

The UI should remain operational and review-oriented. Avoid turning this into a full knowledge-management product.

## 5. What round8 Should Not Do

Do not implement these yet:

- Similar-case retrieval.
- Vector embeddings.
- LLM-generated case summaries.
- Case recommendation during review.
- Multi-user ownership and approval roles.
- Case version tree.
- Work-order conversion.
- Real equipment or enterprise system integration.

These belong to later rounds after manual case capture is stable.

## 6. Suggested Acceptance Criteria

round8 is complete when:

- `case_base_entries` is created automatically in SQLite.
- An engineer can create a case draft from a reviewed event.
- Case drafts are stored in `data/review_state.db`.
- `fixtures/current_snapshot/` remains read-only.
- Duplicate default draft creation for the same event is rejected.
- Case list and detail APIs work.
- Case editable fields can be updated.
- Frontend can create and view a case draft.
- Tests cover:
  - schema initialization,
  - successful case draft creation,
  - duplicate draft rejection,
  - case list and detail queries,
  - case update,
  - fixture non-write behavior.
- Browser verification confirms the case workflow works.

## 7. Recommended Future Sequence

```text
round8: manual case draft creation and editing
round9: deterministic similar-case retrieval
round10: review workflow refinement and LangGraph evaluation
```

This order keeps the system grounded in engineer-confirmed knowledge before adding retrieval or workflow orchestration.
