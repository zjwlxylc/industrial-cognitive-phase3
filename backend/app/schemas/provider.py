from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ProviderStatusDTO(BaseModel):
    configured_provider: str
    live_provider_enabled: bool
    fallback_provider: str | None
    timeout_seconds: int
    supported_fake_providers: list[str]
    real_provider_adapters_available: bool
    network_model_calls_enabled: bool
    adapter_available: bool
    live_mode_enabled: bool
    secret_present: bool
    base_url_present: bool
    model_present: bool
    manual_smoke_flag_enabled: bool
    network_call_allowed: bool
    readiness_blockers: list[str]


class CandidateProviderRunDTO(BaseModel):
    provider_run_id: str
    candidate_report_id: str | None = None
    event_id: str
    provider_mode: str
    provider_name: str
    model_name: str | None = None
    prompt_template_version: str | None = None
    status: str
    fallback_used: bool
    fallback_reason: str | None = None
    duration_ms: int
    request_fingerprint: str
    response_fingerprint: str | None = None
    error_code: str | None = None
    trigger_source: str = "candidate_report"
    created_at: datetime
