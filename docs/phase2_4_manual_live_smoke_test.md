# Phase 2.4 Manual Live Smoke Test

Default verification must not call a real provider. This file documents the
manual-only path for an operator who chooses to run one live smoke test after
reviewing `docs/phase2_4_approval_record.md`.

## Approved Provider Shape

```text
provider_name: real_provider_v1
provider_vendor: deepseek_anthropic
model_name: deepseek-v4-pro[1m]
base_url: https://api.deepseek.com/anthropic
secret_source: environment_variable
```

## Required Environment

```powershell
$env:INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER="real_provider_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED="true"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK="deterministic_local_v1"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_VENDOR="deepseek_anthropic"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL="deepseek-v4-pro[1m]"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL="https://api.deepseek.com/anthropic"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_TIMEOUT_SECONDS="60"
$env:INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED="true"
$env:INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY="<set outside repo>"
```

`DEEPSEEK_API_KEY` is also accepted for compatibility with the PoC config. Do
not write API keys into files.

## Expected Result

A successful smoke test may create one `draft` candidate report and one
sanitized provider audit row. The audit row stores fingerprints and status
metadata only; it must not store raw prompts, raw responses, API keys,
authorization headers, or secrets.

This smoke test must not connect to CNC/PLC/SCADA, OPC-UA/MQTT, MES/ERP/CMMS,
or any production-control system.
