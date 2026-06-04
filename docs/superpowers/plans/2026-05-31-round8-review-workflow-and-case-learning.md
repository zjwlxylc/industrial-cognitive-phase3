# Round8 Review Workflow And Case Learning Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add lightweight, human-curated case draft creation from reviewed events, persisted in the existing SQLite runtime database.

**Architecture:** Extend the round7 SQLite persistence layer with a focused case-base store/service/API. Draft generation remains deterministic and combines fixture event/report data with SQLite review state and feedback. The static frontend gets a small case workflow without changing the safety boundary or introducing a work-order system.

**Tech Stack:** FastAPI, Pydantic v2, SQLite, static HTML/CSS/JavaScript, pytest, FastAPI TestClient.

---

## File Structure

- Modify: `tests/test_mvp_api.py`
  - Add round8 API and persistence tests first.
- Modify: `backend/app/schemas/review_state.py`
  - Add case DTOs and update DTO.
- Modify: `backend/app/adapters/sqlite_review_store.py`
  - Add `case_base_entries` table and CRUD methods.
- Modify: `backend/app/services/review_state_service.py`
  - Add deterministic case draft creation and case update behavior.
- Create: `backend/app/api/routes_cases.py`
  - Add case API endpoints.
- Modify: `backend/app/main.py`
  - Register case routes.
- Modify: `backend/app/static/index.html`
  - Add case action and case tab/panel.
- Modify: `backend/app/static/app.js`
  - Fetch, create, render, and update case entries.
- Modify: `backend/app/static/styles.css`
  - Add compact case list/detail styles.
- Modify: `docs/api_contract.md`
  - Document round8 case APIs.
- Modify: `docs/migration_log.md`
  - Append round8 completion notes after implementation.

---

### Task 1: Write Failing Case API Tests

**Files:**
- Modify: `tests/test_mvp_api.py`

- [ ] **Step 1: Add tests for case creation, duplicate rejection, query, update, and fixture non-write**

Append these tests to `tests/test_mvp_api.py`:

```python
def _mark_viewed_and_confirm(client, event_id: str) -> None:
    viewed = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "mark_viewed",
            "target_status": "viewed",
            "summary": "engineer viewed the event",
        },
    )
    assert viewed.status_code == 200
    confirmed = client.post(
        f"/api/events/{event_id}/review-actions",
        json={
            "action": "confirm_assessment",
            "target_status": "confirmed",
            "summary": "engineer confirmed the assessment",
        },
    )
    assert confirmed.status_code == 200


def _submit_feedback(client, event_id: str) -> dict:
    report = client.get(f"/api/events/{event_id}/report").json()
    response = client.post(
        "/api/feedback",
        json={
            "event_id": event_id,
            "report_id": report["report_id"],
            "review_status": "confirmed",
            "actual_cause": "tool wear confirmed by field inspection",
            "final_action": "replace tool and inspect holder",
            "engineer_notes": "surface finish recovered after tool replacement",
            "human_confirmation": True,
        },
    )
    assert response.status_code == 200
    return response.json()


def test_case_draft_can_be_created_from_reviewed_event(tmp_path, monkeypatch) -> None:
    client, db_path = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _mark_viewed_and_confirm(client, event_id)
    feedback = _submit_feedback(client, event_id)

    response = client.post(f"/api/events/{event_id}/case-draft")

    assert response.status_code == 200
    body = response.json()
    assert body["source_event_id"] == event_id
    assert body["source_report_id"] == feedback["report_id"]
    assert body["review_status"] == "confirmed"
    assert body["confirmed_cause"] == "tool wear confirmed by field inspection"
    assert body["final_action"] == "replace tool and inspect holder"
    assert body["case_status"] == "draft"
    assert db_path.exists()


def test_case_draft_rejects_duplicate_source_event(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _mark_viewed_and_confirm(client, event_id)
    _submit_feedback(client, event_id)

    first = client.post(f"/api/events/{event_id}/case-draft")
    second = client.post(f"/api/events/{event_id}/case-draft")

    assert first.status_code == 200
    assert second.status_code == 409


def test_cases_can_be_listed_read_and_updated(tmp_path, monkeypatch) -> None:
    client, _ = make_client(tmp_path, monkeypatch)
    event_id = client.get("/api/events").json()[0]["event_id"]
    _mark_viewed_and_confirm(client, event_id)
    _submit_feedback(client, event_id)
    created = client.post(f"/api/events/{event_id}/case-draft").json()

    listed = client.get("/api/cases")
    detail = client.get(f"/api/cases/{created['case_id']}")
    updated = client.patch(
        f"/api/cases/{created['case_id']}",
        json={
            "title": "Confirmed tool wear case",
            "applicability_notes": "Applies to rough milling with tool life above 80%.",
            "case_status": "active",
        },
    )

    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert detail.status_code == 200
    assert detail.json()["case_id"] == created["case_id"]
    assert updated.status_code == 200
    assert updated.json()["title"] == "Confirmed tool wear case"
    assert updated.json()["case_status"] == "active"
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_mvp_api.py -q
```

Expected: fail with `404 Not Found` for `/api/events/{event_id}/case-draft` and `/api/cases`.

---

### Task 2: Add Case Schemas

**Files:**
- Modify: `backend/app/schemas/review_state.py`

- [ ] **Step 1: Add case DTOs**

Add below `ReviewTimelineDTO`:

```python
CaseStatus = Literal["draft", "active", "archived"]


class CaseBaseEntryDTO(BaseModel):
    case_id: str
    source_event_id: str
    source_report_id: str
    anomaly_type: str
    machine_id: str
    component_id: str
    review_status: ReviewStatus
    title: str
    symptom_summary: str
    confirmed_cause: str = ""
    final_action: str = ""
    evidence_refs: list[str]
    applicability_notes: str = ""
    case_status: CaseStatus = "draft"
    created_at: datetime
    updated_at: datetime


class CaseBaseEntryUpdateDTO(BaseModel):
    title: str | None = None
    confirmed_cause: str | None = None
    final_action: str | None = None
    applicability_notes: str | None = None
    case_status: CaseStatus | None = None
```

- [ ] **Step 2: Run schema import check**

Run:

```powershell
@'
from backend.app.schemas.review_state import CaseBaseEntryDTO, CaseBaseEntryUpdateDTO
print(CaseBaseEntryDTO.__name__, CaseBaseEntryUpdateDTO.__name__)
'@ | & 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -
```

Expected: prints `CaseBaseEntryDTO CaseBaseEntryUpdateDTO`.

---

### Task 3: Extend SQLite Store

**Files:**
- Modify: `backend/app/adapters/sqlite_review_store.py`

- [ ] **Step 1: Add imports**

Ensure imports include JSON and case DTOs:

```python
import json
```

Extend the schema import:

```python
from backend.app.schemas.review_state import (
    CaseBaseEntryDTO,
    CaseBaseEntryUpdateDTO,
    ReviewStateDTO,
    ReviewTimelineDTO,
)
```

- [ ] **Step 2: Add table creation**

Inside `_ensure_schema()`, add:

```sql
CREATE TABLE IF NOT EXISTS case_base_entries (
  case_id TEXT PRIMARY KEY,
  source_event_id TEXT NOT NULL UNIQUE,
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

- [ ] **Step 3: Add store methods**

Add these methods to `SQLiteReviewStore`:

```python
def list_cases(self) -> list[CaseBaseEntryDTO]:
    with self._connect() as conn:
        rows = conn.execute(
            "SELECT * FROM case_base_entries ORDER BY updated_at DESC, case_id"
        ).fetchall()
    return [self._case(row) for row in rows]


def get_case(self, case_id: str) -> CaseBaseEntryDTO | None:
    with self._connect() as conn:
        row = conn.execute(
            "SELECT * FROM case_base_entries WHERE case_id = ?",
            (case_id,),
        ).fetchone()
    return self._case(row) if row else None


def get_case_by_event(self, event_id: str) -> CaseBaseEntryDTO | None:
    with self._connect() as conn:
        row = conn.execute(
            "SELECT * FROM case_base_entries WHERE source_event_id = ?",
            (event_id,),
        ).fetchone()
    return self._case(row) if row else None


def create_case(self, entry: CaseBaseEntryDTO) -> CaseBaseEntryDTO:
    with self._connect() as conn:
        conn.execute(
            """
            INSERT INTO case_base_entries (
              case_id, source_event_id, source_report_id, anomaly_type, machine_id,
              component_id, review_status, title, symptom_summary, confirmed_cause,
              final_action, evidence_refs, applicability_notes, case_status,
              created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry.case_id,
                entry.source_event_id,
                entry.source_report_id,
                entry.anomaly_type,
                entry.machine_id,
                entry.component_id,
                entry.review_status,
                entry.title,
                entry.symptom_summary,
                entry.confirmed_cause,
                entry.final_action,
                json.dumps(entry.evidence_refs, ensure_ascii=False),
                entry.applicability_notes,
                entry.case_status,
                entry.created_at.isoformat(),
                entry.updated_at.isoformat(),
            ),
        )
    created = self.get_case(entry.case_id)
    if created is None:
        raise LookupError(entry.case_id)
    return created


def update_case(self, case_id: str, payload: CaseBaseEntryUpdateDTO) -> CaseBaseEntryDTO | None:
    current = self.get_case(case_id)
    if current is None:
        return None

    values = payload.model_dump(exclude_unset=True)
    if not values:
        return current

    values["updated_at"] = _now()
    assignments = ", ".join(f"{key} = ?" for key in values)
    params = [*values.values(), case_id]
    with self._connect() as conn:
        conn.execute(
            f"UPDATE case_base_entries SET {assignments} WHERE case_id = ?",
            params,
        )
    return self.get_case(case_id)
```

- [ ] **Step 4: Add row mapper**

Add:

```python
def _case(self, row: sqlite3.Row) -> CaseBaseEntryDTO:
    return CaseBaseEntryDTO(
        case_id=row["case_id"],
        source_event_id=row["source_event_id"],
        source_report_id=row["source_report_id"],
        anomaly_type=row["anomaly_type"],
        machine_id=row["machine_id"],
        component_id=row["component_id"],
        review_status=row["review_status"],
        title=row["title"],
        symptom_summary=row["symptom_summary"],
        confirmed_cause=row["confirmed_cause"] or "",
        final_action=row["final_action"] or "",
        evidence_refs=json.loads(row["evidence_refs"] or "[]"),
        applicability_notes=row["applicability_notes"] or "",
        case_status=row["case_status"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
```

- [ ] **Step 5: Run tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_mvp_api.py -q
```

Expected: case routes still fail with `404`, but no schema/store import errors.

---

### Task 4: Add Case Service Behavior

**Files:**
- Modify: `backend/app/services/review_state_service.py`

- [ ] **Step 1: Add imports**

```python
from datetime import datetime, timezone
from uuid import uuid4

from backend.app.schemas.review_state import CaseBaseEntryDTO, CaseBaseEntryUpdateDTO
```

- [ ] **Step 2: Add public service methods**

Add to `ReviewStateService`:

```python
def list_cases(self) -> list[CaseBaseEntryDTO]:
    self._initialize()
    return self.store.list_cases()


def get_case(self, case_id: str) -> CaseBaseEntryDTO | None:
    self._initialize()
    return self.store.get_case(case_id)


def create_case_draft(self, event_id: str) -> CaseBaseEntryDTO:
    self._initialize()
    if not self._event_exists(event_id):
        raise LookupError(event_id)
    if self.store.get_case_by_event(event_id) is not None:
        raise FileExistsError(event_id)

    event = next(item for item in self.adapter.load_events() if item["event_id"] == event_id)
    report = next((item for item in self.adapter.load_reports() if item["event_id"] == event_id), None)
    if report is None:
        raise LookupError(f"report:{event_id}")

    review_state = self.store.get_state(event_id)
    if review_state is None:
        raise LookupError(event_id)

    feedback_items = self.store.list_feedback(event_id)
    latest_feedback = feedback_items[-1] if feedback_items else None
    now = datetime.now(timezone.utc)
    evidence_refs = [item["evidence_id"] for item in report.get("evidence", [])]

    entry = CaseBaseEntryDTO(
        case_id=f"CASE-{uuid4().hex[:12]}",
        source_event_id=event_id,
        source_report_id=report["report_id"],
        anomaly_type=event["event_type"],
        machine_id=event["machine_id"],
        component_id=event["component_id"],
        review_status=review_state.current_status,
        title=f"{event['event_type']} reviewed case",
        symptom_summary=event.get("feature_summary") or _feature_summary(event),
        confirmed_cause=(latest_feedback.actual_cause if latest_feedback else ""),
        final_action=(latest_feedback.final_action if latest_feedback else ""),
        evidence_refs=evidence_refs,
        applicability_notes=(latest_feedback.engineer_notes if latest_feedback else ""),
        case_status="draft",
        created_at=now,
        updated_at=now,
    )
    return self.store.create_case(entry)


def update_case(self, case_id: str, payload: CaseBaseEntryUpdateDTO) -> CaseBaseEntryDTO | None:
    self._initialize()
    return self.store.update_case(case_id, payload)
```

- [ ] **Step 3: Add helper**

Add at module bottom:

```python
def _feature_summary(event: dict) -> str:
    features = event.get("features", [])
    descriptions = [item.get("description", "") for item in features if item.get("description")]
    return " ".join(descriptions) or event.get("event_type", "")
```

- [ ] **Step 4: Run tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_mvp_api.py -q
```

Expected: case routes still fail with `404`; service imports should be clean.

---

### Task 5: Add Case API Routes

**Files:**
- Create: `backend/app/api/routes_cases.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: Create route file**

Create `backend/app/api/routes_cases.py`:

```python
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.api.deps import review_state_service
from backend.app.schemas.review_state import CaseBaseEntryDTO, CaseBaseEntryUpdateDTO


router = APIRouter()


@router.get("/cases", response_model=list[CaseBaseEntryDTO])
def list_cases() -> list[CaseBaseEntryDTO]:
    return review_state_service().list_cases()


@router.get("/cases/{case_id}", response_model=CaseBaseEntryDTO)
def get_case(case_id: str) -> CaseBaseEntryDTO:
    entry = review_state_service().get_case(case_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return entry


@router.post("/events/{event_id}/case-draft", response_model=CaseBaseEntryDTO)
def create_case_draft(event_id: str) -> CaseBaseEntryDTO:
    try:
        return review_state_service().create_case_draft(event_id)
    except FileExistsError:
        raise HTTPException(status_code=409, detail="Case draft already exists for this event") from None
    except LookupError:
        raise HTTPException(status_code=404, detail="Event or report not found") from None


@router.patch("/cases/{case_id}", response_model=CaseBaseEntryDTO)
def update_case(case_id: str, payload: CaseBaseEntryUpdateDTO) -> CaseBaseEntryDTO:
    entry = review_state_service().update_case(case_id, payload)
    if entry is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return entry
```

- [ ] **Step 2: Register routes**

In `backend/app/main.py`, update import:

```python
from backend.app.api import routes_cases, routes_events, routes_feedback, routes_reports, routes_review_state
```

Add router registration:

```python
app.include_router(routes_cases.router, prefix="/api", tags=["cases"])
```

- [ ] **Step 3: Run tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest tests/test_mvp_api.py -q
```

Expected: new case API tests pass or reveal field mismatches to fix in Tasks 2-4.

---

### Task 6: Add Frontend Case Workflow

**Files:**
- Modify: `backend/app/static/index.html`
- Modify: `backend/app/static/app.js`
- Modify: `backend/app/static/styles.css`

- [ ] **Step 1: Add Cases tab**

In `index.html`, add a tab button:

```html
<button class="tab" data-tab="cases"><i data-lucide="book-open"></i><span>Cases</span></button>
```

Add a case body:

```html
<div id="casesTab" class="tab-body"></div>
```

- [ ] **Step 2: Extend frontend state and selected event load**

In `app.js`, add:

```javascript
cases: [],
```

Fetch cases in `loadInitialData()`:

```javascript
const [snapshot, events, timeseries, cases] = await Promise.all([
  fetchJson("/api/snapshot"),
  fetchJson("/api/events"),
  fetchJson("/api/timeseries"),
  fetchJson("/api/cases"),
]);
state.cases = cases;
```

- [ ] **Step 3: Add create case draft action**

Add a button to `renderReviewActions()` output:

```javascript
<button class="mini-button" id="createCaseDraftButton" type="button">
  <i data-lucide="book-plus"></i><span>Create case draft</span>
</button>
```

Bind it:

```javascript
const caseButton = document.getElementById("createCaseDraftButton");
if (caseButton) {
  caseButton.addEventListener("click", createCaseDraft);
}
```

Add function:

```javascript
async function createCaseDraft() {
  const statusLine = document.getElementById("reviewActionStatus");
  statusLine.textContent = "Creating case draft...";
  try {
    const entry = await postJson(`/api/events/${encodeURIComponent(state.selectedEventId)}/case-draft`, {});
    statusLine.textContent = `Case draft created: ${entry.case_id}`;
    await loadInitialData();
    activateTab("cases");
  } catch (error) {
    statusLine.textContent = `Case draft failed: ${error.message}`;
  }
}
```

- [ ] **Step 4: Render case list**

Add:

```javascript
function renderCases() {
  const target = document.getElementById("casesTab");
  if (!target) {
    return;
  }
  if (!state.cases.length) {
    target.innerHTML = "<p class='muted'>No case drafts yet.</p>";
    return;
  }
  target.innerHTML = state.cases.map((item) => `
    <article class="case-entry">
      <div>
        <strong>${escapeHtml(item.title)}</strong>
        <p class="muted">${escapeHtml(item.case_id)} | ${escapeHtml(item.case_status)} | ${escapeHtml(item.anomaly_type)}</p>
        <p>${escapeHtml(item.symptom_summary)}</p>
        <p class="muted">Cause: ${escapeHtml(item.confirmed_cause || "Not recorded.")}</p>
        <p class="muted">Action: ${escapeHtml(item.final_action || "Not recorded.")}</p>
      </div>
    </article>
  `).join("");
}
```

Call `renderCases()` from `render()`.

- [ ] **Step 5: Add styles**

In `styles.css`, add:

```css
.case-entry {
  border-top: 1px solid var(--line);
  padding: 12px 0;
}
```

- [ ] **Step 6: Run JS syntax check**

Run:

```powershell
node --check backend\app\static\app.js
```

Expected: exit code 0.

---

### Task 7: Document APIs And Verify

**Files:**
- Modify: `docs/api_contract.md`
- Modify: `docs/migration_log.md`

- [ ] **Step 1: Update API contract**

Append:

```markdown
## Case Base

Runtime case entries are stored in `data/review_state.db`.

```text
GET  /api/cases
GET  /api/cases/{case_id}
POST /api/events/{event_id}/case-draft
PATCH /api/cases/{case_id}
```

Case statuses:

```text
draft
active
archived
```

Case drafts are generated deterministically from fixture event/report data plus SQLite review state and feedback. Case entries are review support artifacts only and do not control equipment.
```

- [ ] **Step 2: Run full tests**

Run:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
```

Expected: all tests pass.

- [ ] **Step 3: Browser verification**

Start app, using 8077 if 8076 is occupied:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8077
```

Verify in browser:

```text
1. Open MVP page.
2. Mark first event viewed.
3. Confirm first event.
4. Submit feedback with actual cause and final action.
5. Click Create case draft.
6. Open Cases tab.
7. Confirm the draft appears with source event, cause, action, and draft status.
8. Try Create case draft again and confirm the UI reports duplicate rejection.
```

- [ ] **Step 4: Confirm fixture remains read-only**

Run before and after browser verification:

```powershell
Get-FileHash fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

Expected: hash does not change due to case workflow.

---

## Self-Review Checklist

- [ ] Scope only covers lightweight case draft creation and editing.
- [ ] No OPC-UA/MQTT, MES/ERP/CMMS, real equipment, automatic control, complex permissions, or LangGraph.
- [ ] Tests are written before implementation.
- [ ] Case data is stored in SQLite, not fixtures.
- [ ] Duplicate case creation is explicitly tested.
- [ ] Frontend changes are minimal and reuse the existing static app pattern.
