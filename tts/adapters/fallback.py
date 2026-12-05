"""Primary ElevenLabs adapter with automatic Hindi/English fallback on failure."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from schemas.narration import DirectedNarration, NarrationSegment
from tts.adapters.elevenlabs import ElevenLabsAdapter
from tts.adapters.kokoro_local import KokoroLocalAdapter
from tts.base import StandardizedSegmentAudio, TTSProvider, VoiceInfo
from tts.capabilities import CapabilityComparisonReport, TTSCapabilities


class FallbackTTSProvider(TTSProvider):
    """Uses ElevenLabs first; shifts to Hindi/English Kokoro fallback ONLY if primary fails."""

    def __init__(
        self,
        primary: TTSProvider | None = None,
        fallback: TTSProvider | None = None,
        fallback_voice_id: str | None = None,
    ) -> None:
        self.primary = primary or ElevenLabsAdapter()
        self.fallback = fallback or KokoroLocalAdapter()
        self.fallback_voice_id = fallback_voice_id
        self._primary_failed_reason: str | None = None

    def get_capabilities(self) -> TTSCapabilities:
        if self._primary_failed_reason:
            return self.fallback.get_capabilities()
        return self.primary.get_capabilities()

    def get_available_voices(self) -> list[VoiceInfo]:
        return self.primary.get_available_voices() + self.fallback.get_available_voices()

    def get_voice_settings(self, segment: NarrationSegment, voice_id: str | None = None) -> dict[str, Any]:
        if self._primary_failed_reason:
            return self.fallback.get_voice_settings(segment, voice_id=self.fallback_voice_id)
        return self.primary.get_voice_settings(segment, voice_id=voice_id)

    def validate_request(self, directed: DirectedNarration, voice_id: str | None = None) -> CapabilityComparisonReport:
        if self._primary_failed_reason:
            return self.fallback.validate_request(directed, voice_id=self.fallback_voice_id)
        return self.primary.validate_request(directed, voice_id=voice_id)

    def generate_segment(
        self,
        segment: NarrationSegment,
        output_path: Path,
        voice_id: str | None = None,
    ) -> StandardizedSegmentAudio:
        if not self._primary_failed_reason:
            try:
                return self.primary.generate_segment(segment, output_path, voice_id=voice_id)
            except Exception as exc:
                self._primary_failed_reason = str(exc)

        fb = self.fallback.generate_segment(segment, output_path, voice_id=self.fallback_voice_id)
        fb.provider_payload = {
            **fb.provider_payload,
            "fallback_triggered": True,
            "primary_provider": self.primary.get_capabilities().provider_name,
            "primary_failure_reason": self._primary_failed_reason,
        }
        return fb
