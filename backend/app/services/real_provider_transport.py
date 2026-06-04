from __future__ import annotations

import json
from typing import Protocol


class RealProviderTransport(Protocol):
    def complete_json(self, payload: dict, timeout_seconds: int) -> dict:
        ...


class AnthropicMessagesTransport:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        model_name: str,
        max_tokens: int,
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.model_name = model_name
        self.max_tokens = max_tokens

    def complete_json(self, payload: dict, timeout_seconds: int) -> dict:
        try:
            import anthropic
        except ImportError as exc:
            raise RuntimeError("anthropic package is required for real_provider_v1") from exc

        client = anthropic.Anthropic(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=timeout_seconds,
        )
        response = client.messages.create(
            model=self.model_name,
            max_tokens=self.max_tokens,
            temperature=0.2,
            system=(
                "You draft candidate review material only. Return one JSON object "
                "with title, summary, evidence_refs, missing_information, and safety_notes. "
                "Do not claim final safety approval or control any equipment."
            ),
            messages=[
                {
                    "role": "user",
                    "content": json.dumps(payload, ensure_ascii=False, sort_keys=True),
                }
            ],
        )
        text = "\n".join(
            block.text
            for block in getattr(response, "content", [])
            if getattr(block, "type", None) == "text" and getattr(block, "text", None)
        )
        return _parse_json_text(text)


def _parse_json_text(text: str) -> dict:
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()
    if not stripped.startswith("{"):
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start >= 0 and end > start:
            stripped = stripped[start : end + 1]
    parsed = json.loads(stripped)
    if not isinstance(parsed, dict):
        raise ValueError("provider response must be a JSON object")
    return parsed
