"""TTS capability negotiation report."""

from __future__ import annotations

from pydantic import BaseModel

from schemas.narration import DirectedNarration


class TTSCapabilities(BaseModel):
    provider_name: str
    ssml: bool = False
    speaking_rate: bool = True
    pitch: bool = False
    volume: bool = False
    word_emphasis: bool = False
    emotion: bool = True
    multiple_voice_styles: bool = True
    pronunciation_dictionaries: bool = True
    word_timestamps: bool = False
    streaming_audio: bool = True
    voice_consistency: bool = True
    native_sample_rate: int = 24000


class CapabilityComparisonReport(BaseModel):
    provider_name: str
    segment_count: int
    supported_controls: list[str]
    approximated_controls: list[str]


def compare_ir_to_capabilities(directed: DirectedNarration, caps: TTSCapabilities) -> CapabilityComparisonReport:
    supported = ["pause_control"]
    approximated: list[str] = []
    if caps.speaking_rate:
        supported.append("speaking_rate")
    else:
        approximated.append("speaking_rate")
    for ctrl, flag in (("pitch", caps.pitch), ("volume", caps.volume), ("word_emphasis", caps.word_emphasis)):
        (supported if flag else approximated).append(ctrl)
    return CapabilityComparisonReport(
        provider_name=caps.provider_name,
        segment_count=len(directed.segments),
        supported_controls=supported,
        approximated_controls=approximated,
    )
