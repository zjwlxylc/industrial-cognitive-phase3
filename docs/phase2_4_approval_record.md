# Phase 2.4 Approval Record

approval_status: approved

provider_name: real_provider_v1
provider_vendor: deepseek_anthropic
model_name: deepseek-v4-pro[1m]
secret_source: environment_variable
api_key_env_var: INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY
compatible_api_key_env_var: DEEPSEEK_API_KEY
base_url: https://api.deepseek.com/anthropic
base_url_policy: approved_from_poc_config
timeout_seconds: 60
retry_enabled: false
max_attempts: 1
rate_limit_policy: operator_managed
prompt_response_retention: fingerprints_only
fallback_provider: deterministic_local_v1
manual_live_smoke_test: not_allowed_by_default

## Approval Checklist

- [x] Provider vendor selected.
- [x] Model name selected from PoC configuration.
- [x] Secret source confirmed outside the repository.
- [x] Base URL policy confirmed from PoC configuration.
- [x] Timeout confirmed.
- [x] Retry policy confirmed.
- [x] Rate-limit expectation confirmed.
- [x] Prompt/response retention decision confirmed.
- [x] Redaction checklist accepted.
- [x] Fallback policy confirmed.
- [x] Mocked-transport tests accepted as default verification.
- [x] Manual live smoke test policy confirmed as not allowed by default.

## Boundary

This approval permits implementation of a default-off `real_provider_v1`
adapter with mocked-transport tests. The PoC configuration confirms the
DeepSeek Anthropic-compatible provider, model, and base URL above, but any API
key remains outside the repository and must not be copied into Phase 2 files.

This approval does not approve checked-in secrets, default pytest network calls,
automatic live smoke tests, raw prompt/response retention, or any CNC/PLC/SCADA
or production-control integration.
