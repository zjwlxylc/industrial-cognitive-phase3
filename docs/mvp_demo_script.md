# MVP Demo Script

This script is for a local, single-machine demonstration of the engineer review MVP.

## 1. Reset Runtime State

Optional, recommended before a clean demo:

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

This resets only SQLite runtime review state. Frozen fixtures remain read-only inputs.

## 2. Start MVP

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

Open:

```text
http://127.0.0.1:8076
```

## 3. Demonstrate Event Review

1. Select the first anomaly event.
2. Show the long timeseries chart and anomaly window.
3. Open the `Report`, `Evidence`, and `Agent` tabs.
4. Use `Mark viewed`.
5. Use `Confirm`.
6. Submit feedback with actual cause, final action, and human confirmation.

Talking point:

```text
The MVP supports engineer review and evidence inspection only. It does not control equipment.
```

## 4. Demonstrate Case Learning

1. Click `Create case draft`.
2. Open the `Cases` tab.
3. Show the case draft in `Case base`.
4. Edit title, confirmed cause, final action, applicability notes, or case status.
5. Save the case.

Talking point:

```text
Cases are human-curated review-support artifacts stored in SQLite.
```

## 5. Demonstrate Similar Cases

1. Set one case to `active`.
2. Select another event.
3. Open the `Cases` tab.
4. Show `Similar cases`, score, and match reasons.

Talking point:

```text
Similar-case retrieval is deterministic. It uses no LLM, embeddings, vector database, or reranking.
```

## 6. Demonstrate Candidate Report

1. Open the `Candidate` tab.
2. Click `Generate candidate`.
3. Show the candidate draft, evidence references, missing information, and safety notes.
4. Use `Download Markdown` to export the candidate review material.
5. Click `Mark reviewed` or `Reject draft`.
6. Open `Timeline` and show `Candidate report generated` plus the reviewed/rejected event.

Talking point:

```text
Candidate reports are offline draft material for engineer review. Markdown export is read-only and does not replace the frozen report or final safety review. It does not call a live LLM by default.
```

## 7. Explain Live Provider Boundary

Show the closeout docs:

```text
docs/superpowers/specs/2026-06-01-round15-live-provider-boundary-design.md
docs/superpowers/plans/2026-06-01-round16-live-provider-boundary-implementation.md
docs/round17_mvp_final_handoff_and_closeout.md
```

Talking point:

```text
The MVP stops at live-provider boundary design and planning. Real live-provider adapters are Phase 2 work and are not connected in this MVP.
```

## 8. Demonstrate Reopen Review

1. Select a confirmed, rejected, or archived event.
2. Click `Reopen`.
3. Open `Timeline`.
4. Show the `Review reopened` entry.

Talking point:

```text
Reopen is a manual correction action. It does not rerun diagnosis or trigger automation.
```

## 9. Safety Boundary

State these explicitly during the demo:

```text
No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No complex work-order or permission system.
No LangGraph.
LLM does not participate in deterministic anomaly detection or final safety review.
Candidate reports remain engineer review-support drafts.
No real live-provider adapter is connected during MVP.
```
