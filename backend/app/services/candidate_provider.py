from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import os
from typing import Protocol


DETERMINISTIC_PROVIDER_NAME = "deterministic_local_v1"
REAL_PROVIDER_NAME = "real_provider_v1"
DEFAULT_REAL_PROVIDER_VENDOR = "deepseek_anthropic"
DEFAULT_REAL_PROVIDER_MODEL = "deepseek-v4-pro[1m]"
DEFAULT_REAL_PROVIDER_BASE_URL = "https://api.deepseek.com/anthropic"
MANDATORY_SAFETY_NOTE = (
    "Candidate report is review-support material only and does not replace "
    "engineer safety review or control any CNC/PLC/SCADA equipment."
)


@dataclass(frozen=True)
class CandidateProviderConfig:
    provider_name: str
    live_provider_enabled: bool
    fallback_provider_name: str | None
    timeout_seconds: int


@dataclass(frozen=True)
class RealProviderSettings:
    provider_vendor: str
    model_name: str
    base_url: str
    api_key: str | None
    max_tokens: int


@dataclass(frozen=True)
class CandidateProviderRequest:
    event_id: str
    source_report_id: str
    event_summary: str
    report_summary: str
    allowed_evidence_ids: tuple[str, ...]
    similar_case_titles: tuple[str, ...]
    safety_boundary: str


@dataclass(frozen=True)
class CandidateProviderResult:
    generator_name: str
    title: str
    summary: str
    evidence_refs: list[str]
    missing_information: list[str]
    safety_notes: list[str]


class CandidateReportProvider(Protocol):
    provider_name: str

    def generate(self, request: CandidateProviderRequest) -> CandidateProviderResult:
        ...


class ProviderUnavailableError(RuntimeError):
    pass


class FakeSuccessProvider:
    provider_name = "fake_success_v1"

    def generate(self, request: CandidateProviderRequest) -> CandidateProviderResult:
        return CandidateProviderResult(
            generator_name=self.provider_name,
            title=f"Provider draft for {request.event_id}",
            summary=f"Fake provider summary based on {request.report_summary}",
            evidence_refs=list(request.allowed_evidence_ids[:2]),
            missing_information=["Confirm by engineer inspection."],
            safety_notes=[request.safety_boundary],
        )


class FakeFailureProvider:
    provider_name = "fake_failure_v1"

    def generate(self, request: CandidateProviderRequest) -> CandidateProviderResult:
        raise RuntimeError("fake provider failure")


class RealProviderAdapter:
    provider_name = REAL_PROVIDER_NAME

    def generate(self, request: CandidateProviderRequest) -> CandidateProviderResult:
        config = load_candidate_provider_config()
        transport = real_provider_transport_factory()
        payload = {
            "event_id": request.event_id,
            "source_report_id": request.source_report_id,
            "event_summary": request.event_summary,
            "report_summary": request.report_summary,
            "allowed_evidence_ids": list(request.allowed_evidence_ids),
            "similar_case_titles": list(request.similar_case_titles),
            "safety_boundary": request.safety_boundary,
            "output_contract": {
                "title": "short draft title",
                "summary": "draft review-support summary",
                "evidence_refs": "array using only allowed_evidence_ids",
                "missing_information": "array of items an engineer should confirm",
                "safety_notes": "array of safety caveats; draft only",
            },
        }
        return _real_provider_result(transport.complete_json(payload, config.timeout_seconds))


def load_candidate_provider_config() -> CandidateProviderConfig:
    provider_name = _env(
        "INDUSTRIAL_PHASE2_CANDIDATE_PROVIDER",
        "INDUSTRIAL_MVP_CANDIDATE_PROVIDER",
        DETERMINISTIC_PROVIDER_NAME,
    )
    fallback_name = _env(
        "INDUSTRIAL_PHASE2_LIVE_PROVIDER_FALLBACK",
        "INDUSTRIAL_MVP_LIVE_PROVIDER_FALLBACK",
        DETERMINISTIC_PROVIDER_NAME,
    )
    timeout_raw = _env(
        "INDUSTRIAL_PHASE2_LIVE_PROVIDER_TIMEOUT_SECONDS",
        "INDUSTRIAL_MVP_LIVE_PROVIDER_TIMEOUT_SECONDS",
        "30",
    )
    try:
        timeout_seconds = int(timeout_raw)
    except ValueError:
        timeout_seconds = 30

    return CandidateProviderConfig(
        provider_name=provider_name or DETERMINISTIC_PROVIDER_NAME,
        live_provider_enabled=_env(
            "INDUSTRIAL_PHASE2_LIVE_PROVIDER_ENABLED",
            "INDUSTRIAL_MVP_LIVE_PROVIDER_ENABLED",
            "false",
        ).strip().lower() == "true",
        fallback_provider_name=fallback_name or None,
        timeout_seconds=max(1, timeout_seconds),
    )


def load_real_provider_settings() -> RealProviderSettings:
    max_tokens_raw = _env_any(
        (
            "INDUSTRIAL_PHASE2_LIVE_PROVIDER_MAX_TOKENS",
            "POC_LLM_MAX_TOKENS",
        ),
        "1600",
    )
    try:
        max_tokens = int(max_tokens_raw)
    except ValueError:
        max_tokens = 1600
    return RealProviderSettings(
        provider_vendor=_env_any(
            (
                "INDUSTRIAL_PHASE2_LIVE_PROVIDER_VENDOR",
                "POC_LLM_PROVIDER",
            ),
            DEFAULT_REAL_PROVIDER_VENDOR,
        ),
        model_name=_env_any(
            (
                "INDUSTRIAL_PHASE2_LIVE_PROVIDER_MODEL",
                "POC_LLM_MODEL",
            ),
            DEFAULT_REAL_PROVIDER_MODEL,
        ),
        base_url=_env_any(
            (
                "INDUSTRIAL_PHASE2_LIVE_PROVIDER_BASE_URL",
                "OPENAI_BASE_URL",
            ),
            DEFAULT_REAL_PROVIDER_BASE_URL,
        ),
        api_key=_env_any(
            (
                "INDUSTRIAL_PHASE2_LIVE_PROVIDER_API_KEY",
                "DEEPSEEK_API_KEY",
            ),
            "",
        )
        or None,
        max_tokens=max(1, max_tokens),
    )


def real_provider_transport_factory():
    settings = load_real_provider_settings()
    if not settings.api_key:
        raise ProviderUnavailableError("missing provider API key")
    if not settings.base_url:
        raise ProviderUnavailableError("missing provider base URL")
    if not settings.model_name:
        raise ProviderUnavailableError("missing provider model")
    if os.getenv("INDUSTRIAL_PHASE2_MANUAL_LIVE_SMOKE_ENABLED", "").strip().lower() != "true":
        raise ProviderUnavailableError("manual live smoke flag is not enabled")
    if settings.provider_vendor not in {"deepseek", "deepseek_anthropic", "anthropic"}:
        raise ProviderUnavailableError(f"unsupported provider vendor: {settings.provider_vendor}")

    from backend.app.services.real_provider_transport import AnthropicMessagesTransport

    return AnthropicMessagesTransport(
        api_key=settings.api_key,
        base_url=settings.base_url,
        model_name=settings.model_name,
        max_tokens=settings.max_tokens,
    )


def get_fake_provider(provider_name: str) -> CandidateReportProvider | None:
    if provider_name == "fake_success_v1":
        return FakeSuccessProvider()
    if provider_name == "fake_failure_v1":
        return FakeFailureProvider()
    return None


def supported_fake_provider_names() -> list[str]:
    return ["fake_success_v1", "fake_failure_v1"]


def supported_real_provider_names() -> list[str]:
    return [REAL_PROVIDER_NAME]


def get_real_provider(provider_name: str) -> CandidateReportProvider | None:
    if provider_name == REAL_PROVIDER_NAME:
        return RealProviderAdapter()
    return None


def provider_error_code(exc: Exception) -> str:
    if isinstance(exc, ProviderUnavailableError):
        message = str(exc).lower()
        if "api key" in message:
            return "missing_secret"
        if "base url" in message:
            return "missing_base_url"
        if "model" in message:
            return "missing_model"
        if "manual live smoke" in message:
            return "manual_live_smoke_disabled"
        return "provider_unavailable"
    if isinstance(exc, TimeoutError):
        return "provider_timeout"
    if isinstance(exc, ValueError):
        return "provider_invalid_response"
    return "provider_error"


def validate_provider_result(
    result: CandidateProviderResult,
    allowed_evidence_ids: set[str],
) -> CandidateProviderResult:
    title = result.title.strip()[:160]
    summary = result.summary.strip()
    if not title:
        raise ValueError("provider result title is required")
    if not summary:
        raise ValueError("provider result summary is required")

    evidence_refs = [ref for ref in result.evidence_refs if ref in allowed_evidence_ids]
    missing_information = [item.strip() for item in result.missing_information if item.strip()][:8]
    safety_notes = [item.strip() for item in result.safety_notes if item.strip()][:8]
    if MANDATORY_SAFETY_NOTE not in safety_notes:
        safety_notes.append(MANDATORY_SAFETY_NOTE)

    return CandidateProviderResult(
        generator_name=result.generator_name,
        title=title,
        summary=summary,
        evidence_refs=evidence_refs,
        missing_information=missing_information,
        safety_notes=safety_notes,
    )


def fingerprint_payload(payload: object) -> str:
    if hasattr(payload, "__dataclass_fields__"):
        payload = asdict(payload)
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _env(primary: str, legacy: str, default: str) -> str:
    if primary in os.environ:
        return os.environ[primary]
    return os.getenv(legacy, default)


def _env_any(names: tuple[str, ...], default: str) -> str:
    for name in names:
        if name in os.environ:
            return os.environ[name]
    return default


def _real_provider_result(payload: dict) -> CandidateProviderResult:
    try:
        title = payload["title"]
        summary = payload["summary"]
        evidence_refs = payload.get("evidence_refs", [])
        missing_information = payload.get("missing_information", [])
        safety_notes = payload.get("safety_notes", [])
    except KeyError as exc:
        raise ValueError("invalid provider response shape") from exc
    if not isinstance(title, str) or not isinstance(summary, str):
        raise ValueError("invalid provider response shape")
    if not isinstance(evidence_refs, list):
        raise ValueError("invalid provider response shape")
    if not isinstance(missing_information, list):
        raise ValueError("invalid provider response shape")
    if not isinstance(safety_notes, list):
        raise ValueError("invalid provider response shape")
    return CandidateProviderResult(
        generator_name=REAL_PROVIDER_NAME,
        title=title,
        summary=summary,
        evidence_refs=[str(item) for item in evidence_refs],
        missing_information=[str(item) for item in missing_information],
        safety_notes=[str(item) for item in safety_notes],
    )
