# round11_mvp_hardening_and_handoff_plan

## 1. Background

round7 through round10 turned the MVP into a small engineer review workstation:

- SQLite review state and timeline persistence.
- Engineer feedback stored outside frozen fixtures.
- Human-curated case drafts.
- Deterministic similar-case retrieval.
- Explicit review reopening and frontend case editing.

The remaining MVP need is not another business capability. The useful next step is to make the project easy to reset, demo, verify, and hand off.

## 2. Task

Task name:

```text
round11_mvp_hardening_and_handoff
```

Goal:

```text
Package the MVP for repeatable local demonstration and review by adding a tested runtime reset utility, a demo script, an acceptance checklist, and README handoff notes.
```

## 3. Scope

### 3.1 Runtime reset utility

Add a small script that resets SQLite runtime state:

```text
scripts/reset_runtime_state.py
```

It should delete only the selected SQLite runtime DB and its sidecar files:

```text
review_state.db
review_state.db-wal
review_state.db-shm
```

It must not modify `fixtures/current_snapshot/`.

### 3.2 Demo script document

Add a concise human demo runbook:

```text
docs/mvp_demo_script.md
```

It should cover startup, event review, feedback, case draft creation, similar cases, reopen review, case editing, and safety boundary talking points.

### 3.3 Acceptance checklist

Add a final MVP acceptance checklist:

```text
docs/mvp_acceptance_checklist.md
```

It should list commands, API checks, browser checks, fixture non-write checks, and out-of-scope safety constraints.

### 3.4 README handoff

Update README with current capabilities, reset command, verification commands, and handoff docs.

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

## 5. Acceptance Criteria

round11 is complete when:

- A tested reset utility exists.
- Reset utility tests prove SQLite files are removed and fixture feedback is unchanged.
- Demo script and acceptance checklist docs exist.
- README points to the current round11 handoff flow.
- `pytest -q` passes.
- `node --check backend\app\static\app.js` passes.
- API/browser verification is either completed or a clear limitation is recorded.
