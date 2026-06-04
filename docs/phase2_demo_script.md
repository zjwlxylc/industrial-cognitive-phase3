# Phase 2 Demo Script

This script demonstrates the local Phase 2 provider-gated cognitive assistant
prototype. It is for local review only.

## 1. Start Clean

Optional runtime reset:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

Start:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

Open:

```text
http://127.0.0.1:8076
```

## 2. Event Review

1. Select an event.
2. Review the timeseries window.
3. Open Report, Evidence, and Agent tabs.
4. Mark the event viewed.
5. Confirm or reject the assessment.
6. Save engineer feedback.

Talking point:

```text
Review state is human-owned and persisted in SQLite.
```

## 3. Candidate Draft Review

1. Open Candidate tab.
2. Generate a candidate.
3. Review evidence refs, missing information, safety notes, and provider
   metadata.
4. Fill candidate quality review fields.
5. Mark reviewed or reject draft.
6. Download candidate Markdown.

Talking point:

```text
Candidate drafts are review-support material only and do not replace final
safety review.
```

## 4. Provider Audit

1. Show provider readiness.
2. Generate a fake provider candidate if fake provider mode is configured.
3. Use Provider audit filters by status, error code, provider, and limit.
4. Download sanitized audit Markdown.
5. Show `trigger_source` in audit rows.

Talking point:

```text
Provider audit contains sanitized metadata and fingerprints only.
```

## 5. Manual Smoke Readiness

Show:

```text
adapter_available
live_mode_enabled
secret_present
base_url_present
model_present
manual_smoke_flag_enabled
network_call_allowed
readiness_blockers
```

Do not run real manual smoke during default demo unless the operator explicitly
requests it and has configured secrets outside the repository.

Manual smoke is limited to one explicit attempt per event in the current runtime
database.

## 6. Safety Boundary

State these points explicitly:

```text
No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No complex work orders or permissions.
No LangGraph.
LLM/Agent output does not participate in deterministic anomaly detection.
LLM/Agent output does not participate in final safety review.
Default tests must not call a real provider.
```

## 7. Phase 2.10 Closeout

Show:

```text
docs/phase2_10_final_handoff_and_delivery_package.md
docs/provider_runbook.md
docs/phase3_entry_questions.md
```

Talking point:

```text
Phase 2.10 packages the current prototype and defines Phase 3 entry questions
without implementing Phase 3.
```
