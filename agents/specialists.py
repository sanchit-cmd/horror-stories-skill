"""All Layer-1 & Layer-2 Specialist Film Studio Agents collaborating via AgentMessages."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from narration.director import NarrationDirector
from providers.llm_adapters import get_llm_provider
from schemas.narration import DirectedNarration, NarrationSegment, StoryScriptInput, StoryStage
from schemas.production import (
    AgentMessage,
    AgentRole,
    CameraSpec,
    CharacterRef,
    ColorPaletteSpec,
    EffectsSpec,
    LightingSpec,
    LocationRef,
    MessagePriority,
    ProductionBible,
    SceneSpec,
    ShotSpec,
    TextureSpec,
)
from schemas.story import StoryCategory, StoryIdea

ROOT_DIR = Path(__file__).resolve().parent.parent
PALETTE_PATH = ROOT_DIR / "shared" / "branding" / "palette.json"


def _make_msg(
    round_num: int,
    sender: AgentRole,
    receiver: AgentRole,
    scene_id: str,
    issue: str,
    change: str,
    priority: MessagePriority = MessagePriority.MEDIUM,
) -> AgentMessage:
    return AgentMessage(
        message_id=f"msg_{uuid.uuid4().hex[:8]}",
        round_number=round_num,
        sending_agent=sender,
        receiving_agent=receiver,
        scene_id=scene_id,
        issue_or_recommendation=issue,
        proposed_change=change,
        priority=priority,
        requires_director_approval=True,
    )


def _preset_for_stage(idea: StoryIdea, stage: StoryStage, scene_idx: int, total_scenes: int, text: str) -> str:
    if scene_idx == 1 and idea.category == StoryCategory.SECOND_PERSON_IMMERSIVE:
        return "train_forest_aerial"
    low = text.lower()
    if stage == StoryStage.ENDING or any(k in low for k in ("smiled", "smiling", "grin", "whisper", "slap", "frost", "behind", "closet", "open")):
        return "train_door_reveal"
    if stage == StoryStage.REVELATION or any(k in low for k in ("mirror", "glass", "reflection", "staring")):
        return "mirror_reveal"
    if any(k in low for k in ("list", "manifest", "rule", "note", "letter", "slip", "protocol", "ledger")):
        return "document_prop"
    if scene_idx <= 4 and any(k in low for k in ("bolt", "latch", "lock", "chain", "key", "seatbelt")):
        return "train_latch_macro"
    if idea.category == StoryCategory.FORBIDDEN_PLACE_LEGEND:
        return "mountain_fog_road"
    if idea.category == StoryCategory.NIGHT_SHIFT_RULES:
        return "metro_concourse_b3"
    if idea.category in (StoryCategory.IMPOSSIBLE_MYSTERY, StoryCategory.FOUND_RECORDING) and scene_idx <= 2:
        return "document_prop"
    return "train_corridor_berth"


class DirectorAgent:
    role = AgentRole.DIRECTOR

    def __init__(self) -> None:
        self.llm = get_llm_provider()

    def create_production_bible(self, idea: StoryIdea, directed: DirectedNarration) -> ProductionBible:
        hud_label = (
            "BERTH 32" if idea.category == StoryCategory.SECOND_PERSON_IMMERSIVE else
            "LEVEL B3" if idea.category == StoryCategory.NIGHT_SHIFT_RULES else
            "KM 14" if idea.category == StoryCategory.FORBIDDEN_PLACE_LEGEND else
            "CASE #09"
        )
        hud_time = "2:07 AM" if "2:07" in directed.to_clean_narration().text else (
            "1:12 AM" if "1:12" in directed.to_clean_narration().text else (
                "12:40 AM" if "12:40" in directed.to_clean_narration().text else "3:00 AM"
            )
        )
        return ProductionBible(
            story_id=idea.video_id,
            title=idea.title,
            story_summary=idea.summary,
            central_mystery=idea.central_mystery,
            hud_label=hud_label,
            hud_time=hud_time,
            characters=[
                CharacterRef(
                    character_id="protagonist",
                    name="Protagonist",
                    role="protagonist",
                    appearance="Stylized rounded 2D vector silhouette in warm amber hoodie (#DDA330) lit by phone cyan glow (#7AC7FF).",
                    wardrobe="Desaturated ochre hoodie and dark charcoal jeans",
                    continuity_notes="Maintain consistent hoodie hue and phone-glow directional falloff across all cuts.",
                ),
                CharacterRef(
                    character_id="entity",
                    name="Void Silhouette",
                    role="antagonist",
                    appearance="Tall dark maroon cloaked vector figure with pitch-black oval face void (#030306).",
                    wardrobe="Flowing dark maroon coat merging into shadow",
                    continuity_notes="Withhold close reveal until Revelation/Ending beats.",
                ),
            ],
            locations=[
                LocationRef(
                    location_id="loc_primary",
                    name=idea.setting,
                    environment_preset="train_corridor_berth",
                    environment_details=f"{idea.setting}; stylized dark slate-blue fog and localized warm tungsten bulbs.",
                    recurring_props=["brass door latch", "frosted barred window", "phone glow"],
                    key_light_side="left",
                )
            ],
            visual_style="Stylized 2.5D Dark Vector chiaroscuro (80% midnight slate shadow / 20% localized practical glows).",
            color_palette=ColorPaletteSpec(),
            lighting_style="Low-key chiaroscuro with soft radial blooms around moon, practical lamps, and phone screens.",
            camera_language="Aerial forest push -> 1-point corridor perspective -> macro latch insert -> cracked-door shock reveal.",
            sound_identity=f"Close documentary storytelling over restrained {idea.ambience_hint.value} and tactile ElevenLabs/procedural SFX.",
            continuity_constraints=[
                "Keep Frame 0 free of dead silence or slow fades; start directly inside visual hook.",
                "Maintain cream #F2ECE0 HUD badge in top-left safe zone and crimson/amber lower-third highlights.",
            ],
        )

    def break_into_scenes(self, idea: StoryIdea, bible: ProductionBible, directed: DirectedNarration) -> list[SceneSpec]:
        segs = directed.segments
        scenes: list[SceneSpec] = []
        cursor_ms = 0
        total = len(segs)
        for idx, seg in enumerate(segs, start=1):
            dur = round(max(1.2, seg.estimated_duration_sec), 3)
            dur_ms = int(round(dur * 1000))
            preset = _preset_for_stage(idea, seg.stage, idx, total, seg.text)
            scene_id = f"scene_{idx:02d}"
            plaque = "LEVEL B3" if idea.category == StoryCategory.NIGHT_SHIFT_RULES else (
                "ROOM 04" if idea.category in (StoryCategory.IMPOSSIBLE_MYSTERY, StoryCategory.FOUND_RECORDING) else "BERTH 32"
            )
            scenes.append(
                SceneSpec(
                    scene_id=scene_id,
                    scene_number=idx,
                    stage=seg.stage,
                    location_id="loc_primary",
                    narration_segment_numbers=[seg.segment_number],
                    narration_text=seg.text,
                    visual_description=f"{preset}: {seg.text}",
                    character_refs=["protagonist"] + (["entity"] if seg.stage in (StoryStage.REVELATION, StoryStage.ENDING) else []),
                    shots=[
                        ShotSpec(
                            shot_id=f"{scene_id}_shot_01",
                            scene_id=scene_id,
                            shot_order=1,
                            preset=preset,
                            door_plaque=plaque,
                            duration_sec=dur,
                        )
                    ],
                    duration_sec=dur,
                    start_ms=cursor_ms,
                    end_ms=cursor_ms + dur_ms,
                )
            )
            cursor_ms += dur_ms
        return scenes

    def resolve_messages(self, messages: list[AgentMessage]) -> list[AgentMessage]:
        resolved: list[AgentMessage] = []
        for m in messages:
            copy = m.model_copy()
            copy.approved_by_director = True
            copy.resolution_note = "Director approved dark vector continuity update."
            resolved.append(copy)
        return resolved


class ReferenceStyleAgent:
    role = AgentRole.REFERENCE_STYLE

    def enforce_bible_style(self, bible: ProductionBible) -> tuple[ProductionBible, list[AgentMessage]]:
        updated = bible.model_copy(deep=True)
        if PALETTE_PATH.exists():
            pal = json.loads(PALETTE_PATH.read_text(encoding="utf-8")).get("palette", {})
            updated.color_palette = ColorPaletteSpec(
                void_canvas=pal.get("void_canvas", updated.color_palette.void_canvas),
                midnight_slate=pal.get("midnight_slate", updated.color_palette.midnight_slate),
                fog_steel=pal.get("fog_steel", updated.color_palette.fog_steel),
                hoodie_amber=pal.get("hoodie_amber", updated.color_palette.hoodie_amber),
                tungsten_glow=pal.get("tungsten_glow", updated.color_palette.tungsten_glow),
                phone_cyan=pal.get("phone_cyan", updated.color_palette.phone_cyan),
                crimson_accent=pal.get("crimson_accent", updated.color_palette.crimson_accent),
                off_white_ink=pal.get("off_white_ink", updated.color_palette.off_white_ink),
            )
        msg = _make_msg(
            1,
            self.role,
            AgentRole.DIRECTOR,
            "global",
            "Align palette & IG safe zones to dark-vector-horror-reels skill.",
            "Locked 80/20 chiaroscuro tokens + y=268 HUD / y=1300 caption safe margins.",
        )
        return updated, [msg]


class VisualDirectorAgent:
    role = AgentRole.VISUAL_DIRECTOR

    def apply_to_scene(self, scene: SceneSpec, bible: ProductionBible, round_num: int = 1) -> tuple[SceneSpec, list[AgentMessage]]:
        sc = scene.model_copy(deep=True)
        low = sc.narration_text.lower()
        for sh in sc.shots:
            if sc.stage in (StoryStage.REVELATION, StoryStage.ENDING):
                sh.entity_at_door = True
                sh.eye_glow_alpha = 0.78 if sc.stage == StoryStage.ENDING else 0.35
            if not sh.vfx:
                if sc.stage == StoryStage.HOOK:
                    sh.vfx = ["rain", "dust_embers"] if sh.preset in ("train_forest_aerial", "museum_exterior") else ["dust_embers"]
                elif sc.stage == StoryStage.SETUP:
                    sh.vfx = ["rain"] if any(w in low for w in ("rain", "storm", "night")) else ["dust_embers"]
                elif sc.stage == StoryStage.ESCALATION:
                    sh.vfx = ["light_flicker", "dust_embers"]
                elif sc.stage == StoryStage.REVELATION:
                    if any(w in low for w in ("monitor", "camera", "cctv", "screen")):
                        sh.vfx = ["cctv_glitch", "light_flicker"]
                    else:
                        sh.vfx = ["camera_shake", "red_pulse"]
                else:
                    sh.vfx = ["camera_shake", "red_pulse", "vignette_burn"]
        return sc, []


class CameraDirectorAgent:
    role = AgentRole.CAMERA_DIRECTOR

    def apply_to_scene(self, scene: SceneSpec, bible: ProductionBible, round_num: int = 1) -> tuple[SceneSpec, list[AgentMessage]]:
        sc = scene.model_copy(deep=True)
        preset = sc.shots[0].preset if sc.shots else "train_corridor_berth"
        plaque = sc.shots[0].door_plaque if sc.shots else bible.hud_label
        if preset == "train_forest_aerial":
            sc.camera = CameraSpec(shot_size="wide", angle="high_diagonal", movement="aerial_drift", recipe=preset, focal_point="lit carriage in forest")
        elif preset in ("train_latch_macro", "document_prop"):
            sc.camera = CameraSpec(shot_size="macro_insert", angle="eye_level", movement="tight_slide", recipe=preset, focal_point="brass bolt or paper log")
        elif preset in ("train_door_reveal", "mirror_reveal"):
            sc.camera = CameraSpec(shot_size="close_up", angle="low_dread", movement="slow_push_in", recipe=preset, focal_point="mirror eyes or doorway reveal")
        else:
            sc.camera = CameraSpec(shot_size="medium", angle="one_point_perspective", movement="corridor_push", recipe=preset, focal_point="corridor doorway")

        if sc.shots:
            first = sc.shots[0]
            first.camera_movement = sc.camera.movement
            if preset == "train_latch_macro":
                first.pov_hands = True
            if preset == "train_corridor_berth" and sc.stage in (StoryStage.HOOK, StoryStage.SETUP):
                first.character_style = "stick"
                first.protagonist_acting = "walk_away"
            if sc.stage == StoryStage.ENDING:
                first.character_style = "bust_morph"
                first.protagonist_expr = "grin_horror"

            # @onelightleft12 fast cut pacing: split scenes >= 3.4s into 2 dynamic contrasting shots
            if sc.duration_sec >= 3.4 and len(sc.shots) == 1:
                t1 = round(sc.duration_sec * 0.54, 2)
                t2 = round(max(1.1, sc.duration_sec - t1), 2)
                first.duration_sec = t1
                second_char_style = first.character_style
                second_pov = False
                if preset == "train_forest_aerial":
                    second_preset, second_move, second_char_style = "train_corridor_berth", "corridor_push", "stick"
                elif preset == "document_prop":
                    second_preset, second_move = "train_corridor_berth", "corridor_push"
                elif preset == "train_corridor_berth":
                    if sc.stage == StoryStage.SETUP:
                        second_preset, second_move, second_pov = "train_latch_macro", "tight_slide", True
                    else:
                        second_preset, second_move = "mirror_reveal", "slow_push_in"
                elif preset == "train_latch_macro":
                    second_preset, second_move = "mirror_reveal", "slow_push_in"
                elif preset == "mirror_reveal":
                    first.preset, first.camera_movement = "train_corridor_berth", "whip_pan_left"
                    second_preset, second_move = "mirror_reveal", "slow_push_in"
                elif preset == "train_door_reveal":
                    if sc.stage == StoryStage.ENDING:
                        first.preset, first.camera_movement = "train_door_reveal", "slow_push_in"
                        first.character_style = ""
                        second_preset, second_move = "train_door_reveal", "slow_push_in"
                        second_char_style = "bust_morph"
                    else:
                        first.preset, first.camera_movement = "dread_symbol", "slow_push_in"
                        second_preset, second_move = "train_door_reveal", "slow_push_in"
                else:
                    second_preset, second_move = preset, "whip_pan_left"

                sc.shots.append(
                    ShotSpec(
                        shot_id=f"{sc.scene_id}_shot_02",
                        scene_id=sc.scene_id,
                        shot_order=2,
                        preset=second_preset,
                        camera_movement=second_move,
                        key_light_side=first.key_light_side,
                        character_style=second_char_style,
                        pov_hands=second_pov,
                        speech_bubble=first.speech_bubble,
                        protagonist_acting=first.protagonist_acting,
                        protagonist_expr=first.protagonist_expr,
                        entity_at_door=first.entity_at_door,
                        eye_glow_alpha=first.eye_glow_alpha,
                        door_plaque=plaque,
                        flicker_heavy=first.flicker_heavy,
                        duration_sec=t2,
                    )
                )
        return sc, []


class LightingDirectorAgent:
    role = AgentRole.LIGHTING_DIRECTOR

    def apply_to_scene(self, scene: SceneSpec, bible: ProductionBible, round_num: int = 1, *, prev_side: str | None = None) -> tuple[SceneSpec, list[AgentMessage]]:
        sc = scene.model_copy(deep=True)
        msgs: list[AgentMessage] = []
        is_peak = sc.stage in (StoryStage.REVELATION, StoryStage.ENDING)
        side = prev_side or "left"
        sc.lighting = LightingSpec(
            key_light_side=side,
            color_temperature_k=2800 if is_peak else 4200,
            shadow_depth="deep_obsidian",
            practical_sources=["amber_lamp", "crimson_door_bleed"] if is_peak else ["moonlight_haze", "phone_cyan_glow"],
            exposure_target=0.22 if is_peak else 0.28,
        )
        for sh in sc.shots:
            sh.key_light_side = side
            if is_peak:
                sh.flicker_heavy = True
        if sc.shots and is_peak:
            msgs.append(_make_msg(round_num, self.role, AgentRole.VECTOR_SCENE, sc.scene_id, "Climax requires flickering practical & crimson bleed.", "Enable heavy flicker + crimson glow."))
        return sc, msgs


class TextureEnvironmentAgent:
    role = AgentRole.TEXTURE_ENVIRONMENT

    def apply_to_scene(self, scene: SceneSpec, bible: ProductionBible, round_num: int = 1) -> tuple[SceneSpec, list[AgentMessage]]:
        sc = scene.model_copy(deep=True)
        sc.texture = TextureSpec(surfaces=["brushed_dark_steel", "frosted_bar_glass", "mist_forest_silhouette"], grain_level="subtle_35mm")
        return sc, []


class AnimationDirectorAgent:
    role = AgentRole.ANIMATION_DIRECTOR

    def apply_to_scene(self, scene: SceneSpec, bible: ProductionBible, round_num: int = 1) -> tuple[SceneSpec, list[AgentMessage]]:
        sc = scene.model_copy(deep=True)
        # Extract diegetic whispered/spoken quote if present for @onelightleft12 speech bubble overlays
        bubble = ""
        low = sc.narration_text
        for marker in ("whispers:", "says:", "asked:", "reads:"):
            if marker in low.lower():
                tail = low.split(marker[-1], 1)[-1].strip()
                if 3 <= len(tail) <= 36:
                    bubble = tail
                    break

        for sh in sc.shots:
            if bubble and sh.preset == "train_corridor_berth" and not sh.speech_bubble:
                sh.speech_bubble = bubble
            if sh.character_style == "stick":
                sh.protagonist_acting, sh.protagonist_expr = "walk_away", "uneasy"
                continue
            if sh.character_style == "bust_morph":
                sh.protagonist_acting, sh.protagonist_expr = "shocked", "grin_horror"
                continue
            if sc.stage in (StoryStage.HOOK, StoryStage.SETUP):
                sh.protagonist_acting, sh.protagonist_expr = "phone_hold", "uneasy"
            elif sc.stage == StoryStage.ESCALATION:
                sh.protagonist_acting, sh.protagonist_expr = "look_back", "scared"
            else:
                sh.protagonist_acting, sh.protagonist_expr = "shocked", "shocked"
        return sc, []


class NarrationDirectorAgent:
    role = AgentRole.NARRATION_DIRECTOR

    def __init__(self) -> None:
        self._director = NarrationDirector()

    def direct_script(self, script_input: StoryScriptInput, *, use_llm: bool = False) -> DirectedNarration:
        return self._director.direct(script_input, use_llm=use_llm)


class SoundDirectorAgent:
    role = AgentRole.SOUND_DIRECTOR

    def apply_to_scene(self, scene: SceneSpec, bible: ProductionBible, round_num: int = 1) -> tuple[SceneSpec, list[AgentMessage]]:
        sc = scene.model_copy(deep=True)
        low = sc.narration_text.lower()
        if any(k in low for k in ("bolt", "latch", "lock", "chain", "key")):
            prompt = "heavy brass door latch sliding and locking metallic click"
            cat = "latch"
        elif any(k in low for k in ("tap", "knock", "slap", "glass")):
            prompt = "tense rhythmic tapping on cold frosted train window glass"
            cat = "knock"
        elif any(k in low for k in ("footstep", "boots", "floorboard")):
            prompt = "slow cautious footsteps in dark empty metal corridor"
            cat = "footsteps"
        else:
            prompt = "deep dark horror sub bass dread swell and metallic creak"
            cat = "sting"
        shot_vfx: list[str] = []
        for sh in sc.shots:
            for fx in sh.vfx:
                if fx not in shot_vfx:
                    shot_vfx.append(fx)
        sc.effects = EffectsSpec(
            visual_effects=shot_vfx or ["drifting_dust_motes", "radial_light_bloom"],
            sound_effect_prompt=prompt,
            sound_effect_duration_sec=min(2.2, max(0.8, round(sc.duration_sec * 0.45, 2))),
            sfx_category=cat,
        )
        return sc, []


class VectorSceneAgent:
    role = AgentRole.VECTOR_SCENE


class VideoEditorAgent:
    role = AgentRole.VIDEO_EDITOR
