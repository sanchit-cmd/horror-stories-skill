"""Structured LLM provider adapters (OpenAI-compatible optional API + deterministic offline fallback)."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any


class LLMProvider:
    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_payload: dict[str, Any],
        schema_hint: str,
    ) -> dict[str, Any] | None:
        raise NotImplementedError


class DeterministicStudioLLMAdapter(LLMProvider):
    """Zero-dependency offline fallback returning None so curated deterministic rules drive output."""

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_payload: dict[str, Any],
        schema_hint: str,
    ) -> dict[str, Any] | None:
        return None


class OpenAICompatibleLLMAdapter(LLMProvider):
    """Calls any OpenAI-compatible JSON chat completions endpoint when OPENAI_API_KEY is present."""

    def __init__(self, model: str | None = None, api_key: str | None = None, base_url: str | None = None) -> None:
        self.model = model or os.environ.get("LLM_MODEL", "gpt-4o-mini")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_payload: dict[str, Any],
        schema_hint: str,
    ) -> dict[str, Any] | None:
        if not self.api_key:
            return None
        body = {
            "model": self.model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": f"{system_prompt}\nOutput valid JSON matching: {schema_hint}"},
                {"role": "user", "content": json.dumps(user_payload)},
            ],
            "temperature": 0.4,
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            parsed = json.loads(resp.read().decode("utf-8"))
        content = parsed["choices"][0]["message"]["content"]
        return json.loads(content)


def get_llm_provider(name: str | None = None) -> LLMProvider:
    key = (name or os.environ.get("LLM_PROVIDER", "auto")).strip().lower()
    if key == "openai_compatible" or (key == "auto" and os.environ.get("OPENAI_API_KEY")):
        return OpenAICompatibleLLMAdapter()
    return DeterministicStudioLLMAdapter()
