"""Structured Pydantic schemas for Multi-Agent Film Studio, Three-Layer execution & QC."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from schemas.narration import DirectedNarration, StoryStage


class AgentRole(str, Enum):
    DIRECTOR = "director"
    STORY_HOOK = "story_hook"
    REFERENCE_STYLE = "reference_style"
    VISUAL_DIRECTOR = "visual_director"
    VECTOR_SCENE = "vector_scene"
    CAMERA_DIRECTOR = "camera_director"
    LIGHTING_DIRECTOR = "lighting_director"
    TEXTURE_ENVIRONMENT = "texture_environment"
    ANIMATION_DIRECTOR = "animation_director"
    NARRATION_DIRECTOR = "narration_director"
    SOUND_DIRECTOR = "sound_director"
    VIDEO_EDITOR = "video_editor"
    REVIEWER = "reviewer"


class MessagePriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AgentMessage(BaseModel):
    message_id: str
    round_number: int = Field(default=1, ge=1)
    sending_agent: AgentRole
    receiving_agent: AgentRole
    scene_id: str
    issue_or_recommendation: str
    supporting_context: str = ""
    proposed_change: str
    priority: MessagePriority = MessagePriority.MEDIUM
    requires_director_approval: bool = True
    approved_by_director: bool | None = None
    resolution_note: str = ""


class AgentTask(BaseModel):
    task_id: str
    production_id: str
    agent: AgentRole
    scene_id: str = "global"
    status: str = "completed"
    summary: str = ""


class ColorPaletteSpec(BaseModel):
    void_canvas: str = "#070A12"
    midnight_slate: str = "#0E1526"
    fog_steel: str = "#182236"
    hoodie_amber: str = "#DDA330"
    tungsten_glow: str = "#F5B942"
    phone_cyan: str = "#7AC7FF"
    crimson_accent: str = "#D92B2B"
    off_white_ink: str = "#F4F1EA"


class CharacterRef(BaseModel):
    character_id: str
    name: str
    role: str
    appearance: str
    wardrobe: str
    continuity_notes: str = ""


class LocationRef(BaseModel):
    location_id: str
    name: str
    environment_preset: str
    environment_details: str
    recurring_props: list[str] = Field(default_factory=list)
    key_light_side: str = "left"


class ProductionBible(BaseModel):
    story_id: str
    title: str
    story_summary: str
    central_mystery: str
    hud_label: str = "NIGHT SHIFT"
    hud_time: str = "3:17 AM"
    characters: list[CharacterRef] = Field(default_factory=list)
    locations: list[LocationRef] = Field(default_factory=list)
    visual_style: str = ""
    color_palette: ColorPaletteSpec = Field(default_factory=ColorPaletteSpec)
    lighting_style: str = ""
    camera_language: str = ""
    sound_identity: str = ""
    safe_zone_rules: dict[str, int] = Field(
        default_factory=lambda: {"hud_top_px": 270, "caption_top_px": 1280, "width": 1080, "height": 1920}
    )
    continuity_constraints: list[str] = Field(default_factory=list)


class CameraSpec(BaseModel):
    shot_size: str = "medium"
    angle: str = "eye_level"
    movement: str = "slow_push_in"
    recipe: str = "one_point_corridor"
    focal_point: str = ""
    static_asset_compatible: bool = True


class LightingSpec(BaseModel):
    key_light_side: str = "left"
    color_temperature_k: int = 3400
    shadow_depth: str = "deep_obsidian"
    practical_sources: list[str] = Field(default_factory=list)
    exposure_target: float = 0.25


class TextureSpec(BaseModel):
    surfaces: list[str] = Field(default_factory=list)
    wear_and_aging: str = "muted matte slate with subtle atmospheric mist"
    grain_level: str = "subtle_35mm"


class EffectsSpec(BaseModel):
    visual_effects: list[str] = Field(default_factory=list)
    sound_effect_prompt: str = "subtle dark train rumble and metallic creak"
    sound_effect_duration_sec: float = 1.6
    sfx_category: str = "ambience"


class ShotSpec(BaseModel):
    shot_id: str
    scene_id: str
    shot_order: int = 1
    preset: str = "one_point_corridor"
    camera_movement: str = "corridor_push"
    key_light_side: str = "left"
    character_style: str = ""
    pov_hands: bool = False
    speech_bubble: str = ""
    pause_guard: bool = False
    shadow_glance: bool = False
    protagonist_acting: str = "phone_hold"
    protagonist_expr: str = "uneasy"
    entity_at_door: bool = False
    eye_glow_alpha: float = 0.0
    door_plaque: str = "BERTH 32"
    flicker_heavy: bool = False
    vfx: list[str] = Field(default_factory=list)
    vfx_intensity: float = 0.75
    duration_sec: float = 3.0


class SceneAssetRef(BaseModel):
    silent_clip_path: str = ""
    sfx_path: str = ""
    version: int = 1
    cache_key: str = ""


class SceneSpec(BaseModel):
    scene_id: str
    scene_number: int
    stage: StoryStage
    location_id: str
    narration_segment_numbers: list[int] = Field(default_factory=list)
    narration_text: str
    visual_description: str
    character_refs: list[str] = Field(default_factory=list)
    camera: CameraSpec = Field(default_factory=CameraSpec)
    lighting: LightingSpec = Field(default_factory=LightingSpec)
    texture: TextureSpec = Field(default_factory=TextureSpec)
    effects: EffectsSpec = Field(default_factory=EffectsSpec)
    shots: list[ShotSpec] = Field(default_factory=list)
    duration_sec: float = 3.5
    start_ms: int = 0
    end_ms: int = 3500
    transition_in: str = "hard_cut"
    transition_out: str = "hard_cut"
    continuity_constraints: list[str] = Field(default_factory=list)
    assets: SceneAssetRef = Field(default_factory=SceneAssetRef)


class CreativeSpecPackage(BaseModel):
    story_id: str
    production_id: str
    spec_version: int = 1
    narration_profile: str
    target_duration_sec: float
    video_format: str = "Reel (9:16)"
    bible: ProductionBible
    directed_narration: DirectedNarration
    scenes: list[SceneSpec]
    agent_messages: list[AgentMessage] = Field(default_factory=list)
    agent_task_ids: dict[str, str] = Field(default_factory=dict)
    director_approved: bool = True


class AssetTraceRecord(BaseModel):
    asset_id: str
    production_id: str
    story_id: str
    scene_id: str
    asset_type: str
    version: int
    file_path: str
    provider: str
    cached: bool = False


class MediaExecutionResult(BaseModel):
    production_id: str
    video_id: str
    audio_path: str
    voice_only_audio_path: str
    timings_path: str
    final_video_path: str
    cover_image_path: str = ""
    hyperframes_project_dir: str
    captions_count: int = 0
    tts_provider_used: str = ""
    sfx_provider_used: str = ""
    scene_versions: dict[str, int] = Field(default_factory=dict)
    asset_records: list[AssetTraceRecord] = Field(default_factory=list)
    total_duration_sec: float = 0.0
    resolution: str = "1080x1920"


class IssueSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class ReviewIssue(BaseModel):
    issue_id: str
    scene_id: str
    timestamp_sec: float = 0.0
    category: str
    severity: IssueSeverity
    responsible_agent: AgentRole
    description: str
    recommended_fix: str


class VideoInspectionMetrics(BaseModel):
    width: int
    height: int
    fps: float
    duration_sec: float
    has_video_stream: bool
    has_audio_stream: bool
    sampled_frame_count: int
    mean_luma: float
    luma_std: float
    black_frame_ratio: float
    integrated_lufs: float
    silence_ratio: float
    hyperframes_check_ok: bool
    safe_zone_errors: int = 0


class ReviewReport(BaseModel):
    production_id: str
    round_number: int
    approved: bool
    score: float
    metrics: VideoInspectionMetrics
    issues: list[ReviewIssue] = Field(default_factory=list)
    target_regeneration_scenes: list[str] = Field(default_factory=list)
    summary: str = ""


class ProductionJobResult(BaseModel):
    job_id: str
    production_id: str
    video_id: str
    title: str
    status: str
    video_folder: str
    script_path: str
    final_video_path: str
    cover_image_path: str = ""
    review_rounds: int
    approved_by_qc: bool
    review_score: float
    tts_provider_used: str
    storage_backend: str = "json_and_google_sheets"
    sheets_synced: bool = False
    warnings: list[str] = Field(default_factory=list)
