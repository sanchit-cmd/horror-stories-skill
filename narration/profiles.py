"""Stage-by-stage vocal performance profiles for dark documentary horror Reels."""

from __future__ import annotations

from dataclasses import dataclass

from schemas.narration import (
    AmbienceType,
    NarrationProfileName,
    PaceLevel,
    PitchDirection,
    StoryStage,
    VolumeLevel,
)


@dataclass(frozen=True)
class StageDefaults:
    style: str
    pace: PaceLevel
    target_wpm: int
    volume: VolumeLevel
    pitch_direction: PitchDirection
    emotion: str
    default_pause_ms: int


@dataclass(frozen=True)
class NarrationProfile:
    name: NarrationProfileName
    description: str
    default_ambience: AmbienceType
    ambience_level_db: float
    preferred_voice: str
    stages: dict[StoryStage, StageDefaults]


PROFILES: dict[NarrationProfileName, NarrationProfile] = {
    NarrationProfileName.CINEMATIC_HORROR: NarrationProfile(
        name=NarrationProfileName.CINEMATIC_HORROR,
        description="Calm, atmospheric storyteller shifting to restrained chill on reveals.",
        default_ambience=AmbienceType.ROOM_TONE,
        ambience_level_db=-24.0,
        preferred_voice="am_onyx",
        stages={
            StoryStage.HOOK: StageDefaults("conversational", PaceLevel.MODERATE, 144, VolumeLevel.MEDIUM, PitchDirection.NATURAL, "curiosity", 280),
            StoryStage.SETUP: StageDefaults("steady_conversational", PaceLevel.MODERATE, 134, VolumeLevel.MEDIUM_LOW, PitchDirection.NATURAL, "unease", 220),
            StoryStage.ESCALATION: StageDefaults("controlled_tense", PaceLevel.MODERATE, 140, VolumeLevel.MEDIUM_LOW, PitchDirection.SLIGHTLY_LOWER, "tension", 360),
            StoryStage.REVELATION: StageDefaults("restrained_deliberate", PaceLevel.SLOW, 118, VolumeLevel.LOW, PitchDirection.LOW_CONTROLLED, "dread", 650),
            StoryStage.ENDING: StageDefaults("restrained_precise", PaceLevel.SLOW, 114, VolumeLevel.LOW, PitchDirection.FALLING, "chilling_calm", 850),
        },
    ),
    NarrationProfileName.PSYCHOLOGICAL_HORROR: NarrationProfile(
        name=NarrationProfileName.PSYCHOLOGICAL_HORROR,
        description="Intimate quiet dread leaning into silence.",
        default_ambience=AmbienceType.SUB_DRONE,
        ambience_level_db=-25.0,
        preferred_voice="bm_george",
        stages={
            StoryStage.HOOK: StageDefaults("intimate_close", PaceLevel.MODERATE, 136, VolumeLevel.MEDIUM_LOW, PitchDirection.NATURAL, "paranoia", 340),
            StoryStage.SETUP: StageDefaults("quiet_obsessive", PaceLevel.SLOW, 126, VolumeLevel.LOW, PitchDirection.SLIGHTLY_LOWER, "dread", 260),
            StoryStage.ESCALATION: StageDefaults("tight_breathless", PaceLevel.MODERATE, 134, VolumeLevel.LOW, PitchDirection.LOW_CONTROLLED, "dread", 420),
            StoryStage.REVELATION: StageDefaults("whisper_restrained", PaceLevel.SLOW, 112, VolumeLevel.WHISPER_CLOSE, PitchDirection.LOW_CONTROLLED, "numb_shock", 750),
            StoryStage.ENDING: StageDefaults("lingering_whisper", PaceLevel.VERY_SLOW, 108, VolumeLevel.LOW, PitchDirection.FALLING, "haunted", 950),
        },
    ),
    NarrationProfileName.RULES_HORROR: NarrationProfile(
        name=NarrationProfileName.RULES_HORROR,
        description="Clipped, serious handover warnings with strict caution pauses.",
        default_ambience=AmbienceType.MECHANICAL,
        ambience_level_db=-24.0,
        preferred_voice="am_onyx",
        stages={
            StoryStage.HOOK: StageDefaults("serious_warning", PaceLevel.MODERATE, 146, VolumeLevel.MEDIUM, PitchDirection.NATURAL, "urgency", 260),
            StoryStage.SETUP: StageDefaults("matter_of_fact", PaceLevel.MODERATE, 138, VolumeLevel.MEDIUM, PitchDirection.SLIGHTLY_LOWER, "warning", 240),
            StoryStage.ESCALATION: StageDefaults("alert_tense", PaceLevel.BRISK, 144, VolumeLevel.MEDIUM_LOW, PitchDirection.SLIGHTLY_LOWER, "alarm", 400),
            StoryStage.REVELATION: StageDefaults("cold_deliberate", PaceLevel.SLOW, 118, VolumeLevel.LOW, PitchDirection.LOW_CONTROLLED, "dread", 650),
            StoryStage.ENDING: StageDefaults("clinical_final", PaceLevel.SLOW, 114, VolumeLevel.LOW, PitchDirection.FALLING, "quiet_warning", 900),
        },
    ),
    NarrationProfileName.URBAN_LEGEND: NarrationProfile(
        name=NarrationProfileName.URBAN_LEGEND,
        description="Grounded storytelling tone recounting a local taboo warning.",
        default_ambience=AmbienceType.WIND,
        ambience_level_db=-23.0,
        preferred_voice="am_onyx",
        stages={
            StoryStage.HOOK: StageDefaults("storyteller_direct", PaceLevel.MODERATE, 142, VolumeLevel.MEDIUM, PitchDirection.NATURAL, "intrigue", 300),
            StoryStage.SETUP: StageDefaults("storyteller_grounded", PaceLevel.MODERATE, 134, VolumeLevel.MEDIUM_LOW, PitchDirection.NATURAL, "seriousness", 220),
            StoryStage.ESCALATION: StageDefaults("hushed_storyteller", PaceLevel.MODERATE, 138, VolumeLevel.MEDIUM_LOW, PitchDirection.SLIGHTLY_LOWER, "foreboding", 380),
            StoryStage.REVELATION: StageDefaults("deliberate_confession", PaceLevel.SLOW, 118, VolumeLevel.LOW, PitchDirection.LOW_CONTROLLED, "chill", 640),
            StoryStage.ENDING: StageDefaults("quiet_warning", PaceLevel.SLOW, 115, VolumeLevel.LOW, PitchDirection.FALLING, "unresolved_dread", 880),
        },
    ),
}


def get_profile(name: NarrationProfileName | str) -> NarrationProfile:
    if isinstance(name, str):
        name = NarrationProfileName(name)
    return PROFILES[name]
