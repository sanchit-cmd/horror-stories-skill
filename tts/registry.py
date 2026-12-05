"""TTS Provider Registry."""

from __future__ import annotations

import os

from tts.adapters.elevenlabs import ElevenLabsAdapter
from tts.adapters.fallback import FallbackTTSProvider
from tts.adapters.kokoro_local import KokoroLocalAdapter
from tts.base import TTSProvider


def get_tts_provider(name: str | None = None, *, fallback_voice_id: str | None = None) -> TTSProvider:
    key = (name or os.environ.get("TTS_PROVIDER", "elevenlabs_with_fallback")).strip().lower()
    if key == "elevenlabs_with_fallback":
        return FallbackTTSProvider(fallback_voice_id=fallback_voice_id)
    if key == "elevenlabs":
        return ElevenLabsAdapter()
    if key == "kokoro_local":
        return KokoroLocalAdapter(default_voice=fallback_voice_id or "am_onyx")
    raise ValueError(f"Unknown TTS_PROVIDER: {key!r}")
