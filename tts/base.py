"""Abstract base interface for provider-independent TTS adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from schemas.narration import DirectedNarration, NarrationSegment


class VoiceInfo(BaseModel):
    voice_id: str
    name: str
    language: str = "en-US"
    gender: str = "male"


class StandardizedSegmentAudio(BaseModel):
    segment_number: int
    audio_path: str
    sample_rate: int = 24000
    duration_ms: int
    provider: str
    model: str
    voice_id: str
    applied_controls: list[str] = Field(default_factory=list)
    approximated_controls: list[str] = Field(default_factory=list)
    unavailable_controls: list[str] = Field(default_factory=list)
    provider_payload: dict[str, Any] = Field(default_factory=dict)
    word_timestamps: list[dict[str, Any]] | None = None


class TTSProvider(ABC):
    @abstractmethod
    def get_capabilities(self) -> Any:
        ...

    @abstractmethod
    def get_available_voices(self) -> list[VoiceInfo]:
        ...

    @abstractmethod
    def get_voice_settings(self, segment: NarrationSegment, voice_id: str | None = None) -> dict[str, Any]:
        ...

    @abstractmethod
    def validate_request(self, directed: DirectedNarration, voice_id: str | None = None) -> Any:
        ...

    @abstractmethod
    def generate_segment(
        self,
        segment: NarrationSegment,
        output_path: Path,
        voice_id: str | None = None,
    ) -> StandardizedSegmentAudio:
        ...
