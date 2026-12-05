"""Pydantic schemas for Horror Story generation, Hooks, Story Critic, and Job specs."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from schemas.narration import AmbienceType, NarrationProfileName


class StoryCategory(str, Enum):
    SECOND_PERSON_IMMERSIVE = "second_person_immersive"
    NIGHT_SHIFT_RULES = "night_shift_rules"
    FORBIDDEN_PLACE_LEGEND = "forbidden_place_legend"
    IMPOSSIBLE_MYSTERY = "impossible_mystery"
    FOUND_RECORDING = "found_recording"


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    AWAITING_SCRIPT_APPROVAL = "awaiting_script_approval"
    COMPLETED = "completed"
    FAILED = "failed"


class StoryIdea(BaseModel):
    video_id: str
    title: str
    category: StoryCategory
    subgenre: str
    setting: str
    central_mystery: str
    summary: str
    ambience_hint: AmbienceType = AmbienceType.ROOM_TONE
    narration_profile: NarrationProfileName = NarrationProfileName.CINEMATIC_HORROR


class HookOption(BaseModel):
    hook_number: int = Field(..., ge=1, le=5)
    angle: str
    text: str = Field(..., min_length=5)


class HookScore(BaseModel):
    hook_number: int
    curiosity: int = Field(..., ge=1, le=10)
    immediate_impact: int = Field(..., ge=1, le=10)
    originality: int = Field(..., ge=1, le=10)
    clarity: int = Field(..., ge=1, le=10)
    emotional_tension: int = Field(..., ge=1, le=10)
    retention_potential: int = Field(..., ge=1, le=10)
    overall_score: float = Field(..., ge=1.0, le=10.0)


class HookEvaluationResult(BaseModel):
    scores: list[HookScore]
    selected_hook_number: int
    selected_hook_text: str
    selection_reason: str


class WrittenStory(BaseModel):
    video_id: str
    title: str
    hook: str
    setup: str
    escalation: str
    climax: str
    ending: str
    word_count: int
    central_mystery: str
    main_source_of_fear: str
    escalation_mechanism: str
    final_twist: str


class StoryQualityReport(BaseModel):
    hook_strength: int = Field(..., ge=1, le=10)
    suspense: int = Field(..., ge=1, le=10)
    originality: int = Field(..., ge=1, le=10)
    story_logic: int = Field(..., ge=1, le=10)
    ending: int = Field(..., ge=1, le=10)
    overall_reel_potential: int = Field(..., ge=1, le=10)
    passed: bool
    issues: list[str] = Field(default_factory=list)
    revision_applied: bool = False


class JobCreateRequest(BaseModel):
    title: str = ""
    topic: str = ""
    category: StoryCategory | None = None
    narration_profile: NarrationProfileName = NarrationProfileName.CINEMATIC_HORROR
    tts_provider: str = "elevenlabs_with_fallback"
    voice_id: str | None = None
    format: str = "Reel (9:16)"
    width: int = 1080
    height: int = 1920
    fps: int = 30
    target_duration_sec: float = 42.0
    auto_approve_script: bool = True
    existing_video_folder: str | None = None
    custom_script_text: str = ""
    custom_audio_path: str | None = None
    series_label: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)
