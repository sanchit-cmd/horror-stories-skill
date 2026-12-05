"""Canonical Narration IR & Audio Rendering Pydantic contracts."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class NarrationProfileName(str, Enum):
    CINEMATIC_HORROR = "cinematic_horror"
    PSYCHOLOGICAL_HORROR = "psychological_horror"
    RULES_HORROR = "rules_horror"
    URBAN_LEGEND = "urban_legend"


class StoryStage(str, Enum):
    HOOK = "hook"
    SETUP = "setup"
    ESCALATION = "escalation"
    REVELATION = "revelation"
    ENDING = "ending"


class PaceLevel(str, Enum):
    VERY_SLOW = "very_slow"
    SLOW = "slow"
    MODERATE = "moderate"
    BRISK = "brisk"


class VolumeLevel(str, Enum):
    WHISPER_CLOSE = "whisper_close"
    LOW = "low"
    MEDIUM_LOW = "medium_low"
    MEDIUM = "medium"
    MEDIUM_HIGH = "medium_high"


class PitchDirection(str, Enum):
    NATURAL = "natural"
    SLIGHTLY_LOWER = "slightly_lower"
    LOW_CONTROLLED = "low_controlled"
    SLIGHTLY_HIGHER = "slightly_higher"
    FALLING = "falling"


class PauseCategory(str, Enum):
    MICRO = "micro"
    DRAMATIC = "dramatic"
    PRE_REVEAL = "pre_reveal"
    ENDING_HOLD = "ending_hold"


class AmbienceType(str, Enum):
    ROOM_TONE = "room_tone"
    SUB_DRONE = "sub_drone"
    TRAIN_AMBIENCE = "train_ambience"
    WIND = "wind"
    MECHANICAL = "mechanical"
    TELEPHONE_RING = "telephone_ring"


class EmphasisRule(BaseModel):
    target: str
    intensity: str = "moderate"


class PronunciationCue(BaseModel):
    term: str
    spoken_as: str


class DeliverySpec(BaseModel):
    style: str = "conversational"
    pace: PaceLevel = PaceLevel.MODERATE
    target_wpm: int = Field(default=134, ge=80, le=190)
    volume: VolumeLevel = VolumeLevel.MEDIUM_LOW
    pitch_direction: PitchDirection = PitchDirection.NATURAL
    emotion: str = "unease"


class NarrationSegment(BaseModel):
    segment_number: int = Field(..., ge=1)
    stage: StoryStage
    text: str = Field(..., min_length=1)
    delivery: DeliverySpec
    pause_after_ms: int = Field(default=250, ge=0, le=4000)
    pause_category: PauseCategory = PauseCategory.MICRO
    emphasis: list[EmphasisRule] = Field(default_factory=list)
    pronunciation: list[PronunciationCue] = Field(default_factory=list)
    ambience: AmbienceType = AmbienceType.ROOM_TONE
    sfx_hint: str = ""
    estimated_duration_sec: float = Field(default=3.0, gt=0.1)


class CleanNarration(BaseModel):
    story_id: str
    title: str = ""
    text: str
    segments_text: list[str]


class DirectedNarration(BaseModel):
    story_id: str
    title: str = ""
    narration_profile: NarrationProfileName = NarrationProfileName.CINEMATIC_HORROR
    target_duration_sec: float = Field(default=42.0, gt=5.0, le=300.0)
    total_estimated_duration_sec: float = Field(default=0.0, ge=0.0)
    narrator_identity: str = "Calm, grounded documentary horror storyteller."
    segments: list[NarrationSegment] = Field(..., min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)

    def to_clean_narration(self) -> CleanNarration:
        segs = [s.text for s in self.segments]
        return CleanNarration(story_id=self.story_id, title=self.title, text=" ".join(segs), segments_text=segs)


class StoryScriptInput(BaseModel):
    story_id: str
    title: str = ""
    narration_profile: NarrationProfileName = NarrationProfileName.CINEMATIC_HORROR
    target_duration_sec: float = Field(default=42.0, gt=5.0, le=300.0)
    hook: str = ""
    setup: str = ""
    escalation: str = ""
    climax: str = ""
    ending: str = ""
    raw_text: str = ""
    ambience_hint: AmbienceType | None = None
    pronunciation_glossary: list[PronunciationCue] = Field(default_factory=list)


class SegmentTiming(BaseModel):
    segment_number: int
    scene_number: int
    stage: StoryStage
    text: str
    start_ms: int
    end_ms: int
    speech_duration_ms: int
    pause_after_ms: int
    provider: str
    voice_id: str
    approximated_controls: list[str] = Field(default_factory=list)
    word_timestamps: list[dict[str, Any]] | None = None


class RenderResult(BaseModel):
    story_id: str
    provider: str
    voice_id: str
    final_audio_path: str
    voice_only_audio_path: str
    directed_narration_path: str
    clean_narration_path: str
    timing_manifest_path: str
    duration_sec: float
    capability_report: dict[str, Any] = Field(default_factory=dict)
    segment_timings: list[SegmentTiming] = Field(default_factory=list)
