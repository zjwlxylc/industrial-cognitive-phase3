# Phase 3.5.1 Release Evidence Snapshot Schema

Date: 2026-06-02

## Purpose

Phase 3.5.1 defines the local release evidence snapshot shape. The snapshot is
an evidence record only. It is not an approval record, does not replace human
approval, and does not authorize provider expansion, real provider access,
industrial-system access, retries, background provider calls, API changes,
frontend features, work orders, complex permissions, or production control.

Phase 3.5 does not add provider capability, provider execution paths, API
behavior, frontend behavior, industrial connectors, retries, background provider
calls, work-order behavior, permission systems, or production-control behavior.

## Required Fields

```text
phase_scope=<specific Phase 3.5 evidence scope>
generated_at=<UTC ISO-8601 timestamp>
git_head=<current Git commit SHA>
git_status.status_clean=<true or false>
git_status.short=<git status --short lines>
governance_gate=<current local gate result>
drift_scan=<current docs drift scan result>
fixture_feedback_hash=<SHA256 for fixtures/current_snapshot/feedback/interactive_feedback_records.json>
default_tests_call_real_provider=false
sensitive_scan_command=<command reference only>
verification_commands=<command reference list only>
rollback_target=v0.2.0-phase2-complete
safety_boundary_summary=<persistent boundary summary>
```

`default_tests_call_real_provider=false` remains mandatory evidence. A dirty
Git working tree does not block snapshot generation, but the snapshot must
record `git_status.status_clean=false` and include the dirty short-status
lines.

## What The Snapshot Records

- Current local governance gate result.
- Current documentation drift scan result.
- Current fixture feedback SHA256 value.
- Current Git HEAD and working tree status.
- Verification commands that still need to be run and recorded separately.
- The persistent safety boundary.

## What The Snapshot Cannot Prove

The snapshot is not a production safety system. It cannot prove plant safety,
provider security, real provider readiness, industrial-system readiness,
runtime correctness, operator training, network isolation, secret rotation, or
deployment readiness.

The snapshot does not replace `pytest`, `node --check`, `rg`, manual approval,
or actual command execution evidence. Passing or generating the snapshot does
not approve real provider access, provider expansion, new provider adapters,
retries, background provider calls, API changes, frontend features,
CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS, work orders, complex permissions,
automatic shutdown, automatic machining-parameter changes, LangGraph, or
production-control behavior.

## Persistent Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No LLM/Agent participation in deterministic anomaly detection.
No LLM/Agent participation in final safety review.
Default tests must not call a real provider.
Provider output remains draft candidate review-support material only.
