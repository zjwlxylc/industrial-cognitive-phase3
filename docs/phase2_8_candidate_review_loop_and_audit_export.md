# Phase 2.8 Candidate Review Loop And Audit Export

Date: 2026-06-02

## Scope

Phase 2.8 strengthens the human review loop for candidate drafts:

- candidate reports can store engineer-owned quality review metadata,
- reviewed/rejected candidate updates can record usefulness, evidence
  alignment, missing or wrong points, engineer notes, and reviewed time,
- candidate Markdown downloads record sanitized runtime export audit summaries,
- Candidate tab exposes compact quality review controls and export summaries.

## API And Storage

`PATCH /api/candidate-reports/{candidate_report_id}` still only allows:

```text
draft -> reviewed
draft -> rejected
```

The request may include:

```text
quality_usefulness
evidence_alignment
missing_or_wrong_points
engineer_notes
```

These fields are human review metadata on the candidate report. They do not
change event review state, deterministic anomaly detection, case status, or
final safety review.

Markdown export now records rows in the runtime SQLite table:

```text
candidate_export_records
```

Export records include candidate id, event id, export format, export scope,
sanitized flag, and exported timestamp only. They do not store Markdown content,
raw provider prompts, raw provider responses, API keys, Authorization headers,
or secrets.

## Safety Boundary

Phase 2.8 does not add provider execution paths, external system integrations,
or equipment-control behavior. Provider output remains draft review-support
material only.

The system still does not:

- connect to real CNC/PLC/SCADA,
- perform automatic shutdown,
- automatically change machining parameters,
- connect OPC-UA/MQTT,
- connect MES/ERP/CMMS,
- add complex work orders or permissions,
- introduce LangGraph,
- let LLM/Agent output participate in deterministic anomaly detection,
- let LLM/Agent output participate in final safety review.

## Verification

Planned verification:

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --check backend\app\static\app.js
Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json
rg -n "sk-[A-Za-z0-9]|Bearer\s+[A-Za-z0-9._-]+|Authorization\s*:" .
```
