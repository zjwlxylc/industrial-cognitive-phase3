# Phase 3.9 Workspace Naming Cleanup

Date: 2026-06-03

## Purpose

Phase 3.9 performs the actual workspace directory rename that Phase 3.8 planned.
It runs after Phase 3 closeout and before Phase 4 planning.

This is an actual workspace directory rename from:

```text
industrial-cognitive-phase2
```

to:

```text
industrial-cognitive-system
```

Rename command:

```powershell
git mv industrial-cognitive-phase2 industrial-cognitive-system
```

No runtime/provider/API/frontend behavior changed.

## Why This Rename Exists

The old directory name, `industrial-cognitive-phase2`, was accurate when the
workspace started as the Phase 2 provider-boundary project. The same workspace
then continued through Phase 3 governance/readiness closeout. The new directory
name, `industrial-cognitive-system`, removes the misleading phase-specific name
before Phase 4 planning begins.

## What Changed

- The tracked workspace directory is renamed.
- Active README run/verify paths point to `industrial-cognitive-system`.
- Active governance documents reference this Phase 3.9 cleanup record.
- Phase 4 can start from the renamed workspace.

## What Did Not Change

- No provider adapter was added.
- No provider execution path was added.
- No API behavior changed.
- No frontend behavior changed.
- No retry/background provider call was added.
- No runtime database behavior changed.
- No industrial connector was added.
- No work-order or permission behavior changed.
- No production-control behavior changed.
- `default_tests_call_real_provider=false` remains explicit.

## Follow-Up Rule

Historical records may still mention `industrial-cognitive-phase2` when they
describe prior work. Active runbooks, README entry points, and Phase 4 planning
should use `industrial-cognitive-system`.

## Standalone Public Package

This public Phase 3 package is named:

```text
industrial-cognitive-phase3
```

The standalone package preserves the Phase 3 closeout evidence and customer
demonstration materials without adding runtime/provider/API/frontend behavior.

## Persistent Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No LangGraph.
No new provider adapter or provider execution path.
No new API or frontend feature.
No retry/background provider call.
No complex work-order or complex permission system.
LLM/Agent does not participate in deterministic anomaly detection or final safety review.
Default tests must not call a real provider.
Provider output remains draft candidate review-support material only.
