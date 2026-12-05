"""Frame-accurate Director & Producer for 'The Museum Night Shift' using supplied WAV narration."""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import uuid
from pathlib import Path

import numpy as np
from scipy.io import wavfile

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from agents.reviewer import VideoReviewerAgent  # noqa: E402
from narration.renderer import AudioRenderer, _load_wav_mono, synthesize_ambience_bed  # noqa: E402
from providers.vector_video import VectorHyperFramesVideoProvider  # noqa: E402
from rendering.cover_generator import render_reel_cover_jpg  # noqa: E402
from rendering.hyperframes_renderer import (  # noqa: E402
    AudioTrackCue,
    HyperFramesRenderer,
    VideoClipCue,
    build_lower_third_captions,
    export_captions_srt_and_json,
)
from schemas.narration import (  # noqa: E402
    AmbienceType,
    DeliverySpec,
    DirectedNarration,
    EmphasisRule,
    NarrationProfileName,
    NarrationSegment,
    RenderResult,
    SegmentTiming,
    StoryStage,
)
from schemas.production import (  # noqa: E402
    AssetTraceRecord,
    CameraSpec,
    CreativeSpecPackage,
    EffectsSpec,
    LightingSpec,
    ProductionBible,
    ProductionJobResult,
    SceneSpec,
    ShotSpec,
    TextureSpec,
)
from storage.json_repository import JsonStudioRepository  # noqa: E402
from storage.sync_manager import GoogleSheetsSyncManager  # noqa: E402
from tts.adapters.fallback import FallbackTTSProvider  # noqa: E402
from tts.sound_effects import SoundEffectCue, SoundEffectsEngine  # noqa: E402

UPLOADED_WAV = Path(
    "/home/sanchitnigam/.gemini/antigravity/brain/e265ec15-e124-42a1-97de-f6392b420380/.user_uploaded/uploaded_media_1796481958382.wav"
)

# Exact spoken clauses & burst timestamps directly measured from uploaded_media_1796481958382.wav (60.400 s)
SEGMENTS_TIMED: list[dict[str, object]] = [
    {"seg": 1, "stage": StoryStage.HOOK, "start_ms": 0, "end_ms": 4580, "text": "You work the night shift at a museum with seventeen statues.", "emph": ["seventeen"]},
    {"seg": 2, "stage": StoryStage.SETUP, "start_ms": 5540, "end_ms": 8780, "text": "On your first night, the manager gives you three rules.", "emph": ["three", "rules"]},
    {"seg": 3, "stage": StoryStage.SETUP, "start_ms": 9600, "end_ms": 10050, "text": "First:", "emph": ["First"]},
    {"seg": 4, "stage": StoryStage.SETUP, "start_ms": 10620, "end_ms": 13000, "text": "Never count the statues after midnight.", "emph": ["Never", "midnight"]},
    {"seg": 5, "stage": StoryStage.SETUP, "start_ms": 14060, "end_ms": 14450, "text": "Second:", "emph": ["Second"]},
    {"seg": 6, "stage": StoryStage.SETUP, "start_ms": 15040, "end_ms": 17200, "text": "If you hear footsteps in Gallery Four,", "emph": ["footsteps", "Gallery Four"]},
    {"seg": 7, "stage": StoryStage.SETUP, "start_ms": 17560, "end_ms": 18120, "text": "keep walking.", "emph": ["walking"]},
    {"seg": 8, "stage": StoryStage.ESCALATION, "start_ms": 18980, "end_ms": 20120, "text": "The floor is carpeted.", "emph": ["carpeted"]},
    {"seg": 9, "stage": StoryStage.ESCALATION, "start_ms": 20720, "end_ms": 21720, "text": "Nobody should be there.", "emph": ["Nobody"]},
    {"seg": 10, "stage": StoryStage.ESCALATION, "start_ms": 23360, "end_ms": 23740, "text": "Third:", "emph": ["Third"]},
    {"seg": 11, "stage": StoryStage.ESCALATION, "start_ms": 24220, "end_ms": 25480, "text": "If a display is empty,", "emph": ["empty"]},
    {"seg": 12, "stage": StoryStage.ESCALATION, "start_ms": 26080, "end_ms": 27440, "text": "don't look for what belongs in it.", "emph": ["look"]},
    {"seg": 13, "stage": StoryStage.ESCALATION, "start_ms": 29060, "end_ms": 30320, "text": "At 2:46 AM,", "emph": ["2:46"]},
    {"seg": 14, "stage": StoryStage.ESCALATION, "start_ms": 30780, "end_ms": 32080, "text": "you hear footsteps behind you.", "emph": ["behind"]},
    {"seg": 15, "stage": StoryStage.ESCALATION, "start_ms": 33500, "end_ms": 34220, "text": "You keep walking.", "emph": ["walking"]},
    {"seg": 16, "stage": StoryStage.REVELATION, "start_ms": 35880, "end_ms": 38340, "text": "Then the security monitor shows an empty display.", "emph": ["empty"]},
    {"seg": 17, "stage": StoryStage.REVELATION, "start_ms": 39520, "end_ms": 40080, "text": "You look up.", "emph": ["up"]},
    {"seg": 18, "stage": StoryStage.REVELATION, "start_ms": 41460, "end_ms": 43760, "text": "The statue is standing at the end of the hallway.", "emph": ["standing", "hallway"]},
    {"seg": 19, "stage": StoryStage.REVELATION, "start_ms": 44880, "end_ms": 45280, "text": "You blink.", "emph": ["blink"]},
    {"seg": 20, "stage": StoryStage.REVELATION, "start_ms": 46960, "end_ms": 47520, "text": "It's closer.", "emph": ["closer"]},
    {"seg": 21, "stage": StoryStage.REVELATION, "start_ms": 48980, "end_ms": 49940, "text": "You run for the exit,", "emph": ["run", "exit"]},
    {"seg": 22, "stage": StoryStage.REVELATION, "start_ms": 50300, "end_ms": 52000, "text": "but every statue is now facing you.", "emph": ["facing"]},
    {"seg": 23, "stage": StoryStage.ENDING, "start_ms": 53460, "end_ms": 54100, "text": "The next morning,", "emph": ["morning"]},
    {"seg": 24, "stage": StoryStage.ENDING, "start_ms": 54460, "end_ms": 56680, "text": "the manager counts eighteen statues.", "emph": ["eighteen"]},
    {"seg": 25, "stage": StoryStage.ENDING, "start_ms": 58520, "end_ms": 59820, "text": "One is wearing your uniform.", "emph": ["uniform"]},
]

# Frame-accurate visual Scene & Shot Choreography covering 0.000s -> 60.400s cleanly
SCENES_BLUEPRINT: list[dict[str, object]] = [
    {
        "scene_id": "scene_01",
        "stage": StoryStage.HOOK,
        "start_ms": 0,
        "end_ms": 5200,
        "segs": [1],
        "desc": "Moonlit museum exterior push-in as Security Guard enters; cuts inside grand gallery of 17 pale stone statues.",
        "shots": [
            {"preset": "museum_exterior", "dur": 2.65, "move": "aerial_drift", "vfx": ["rain"], "vfx_intensity": 0.90},
            {"preset": "museum_gallery_statues", "dur": 2.55, "move": "corridor_push", "vfx": ["dust_embers"], "vfx_intensity": 0.65},
        ],
        "hud": {"value": "17", "unit": "STATUES", "sub": "MUSEUM · LOBBY", "col": "#F4F5F7"},
        "sfx": ("quiet museum night air room tone", "ambience", 4.5, 0.28),
    },
    {
        "scene_id": "scene_02",
        "stage": StoryStage.SETUP,
        "start_ms": 5200,
        "end_ms": 9450,
        "segs": [2],
        "desc": "Museum Manager in formal blazer & tie hands the Security Guard brass keys and the Three Rules paper under warm foyer lamp.",
        "shots": [
            {"preset": "museum_manager_handover", "dur": 4.25, "move": "tight_slide", "vfx": ["dust_embers"], "vfx_intensity": 0.55},
        ],
        "hud": {"value": "3 RULES", "unit": "", "sub": "FIRST NIGHT BRIEFING", "col": "#F4F5F7"},
        "sfx": ("subtle paper rustle and metal keys clink", "metal_latch", 1.8, 0.45),
    },
    {
        "scene_id": "scene_03",
        "stage": StoryStage.SETUP,
        "start_ms": 9450,
        "end_ms": 13900,
        "segs": [3, 4],
        "desc": "Rule One: Wall clock strikes 12:00 Midnight in front of rigid gallery statues; Guard avoids counting them.",
        "shots": [
            {"preset": "museum_midnight_clock", "dur": 4.45, "move": "slow_push_in", "vfx": ["light_flicker", "dust_embers"], "vfx_intensity": 0.65},
        ],
        "hud": {"value": "12:00", "unit": "AM", "sub": "RULE 01 · DO NOT COUNT", "col": "#F4C542"},
        "sfx": ("mechanical antique clock tick tock midnight", "tick", 3.4, 0.42),
    },
    {
        "scene_id": "scene_04",
        "stage": StoryStage.ESCALATION,
        "start_ms": 13900,
        "end_ms": 22900,
        "segs": [5, 6, 7, 8, 9],
        "desc": "Rule Two: Guard walks down dark crimson-carpeted Gallery Four with flashlight while an indistinct shadow glides at the far end.",
        "shots": [
            {"preset": "museum_gallery4_corridor", "dur": 5.0, "move": "corridor_push", "shadow": False, "vfx": ["light_flicker", "dust_embers"], "vfx_intensity": 0.65},
            {"preset": "museum_gallery4_corridor", "dur": 4.0, "move": "slow_push_in", "shadow": True, "vfx": ["light_flicker", "dust_embers"], "vfx_intensity": 0.78},
        ],
        "hud": {"value": "GALLERY 4", "unit": "", "sub": "RULE 02 · CARPETED FLOOR", "col": "#F4C542"},
        "sfx": ("soft footsteps walking on thick carpeted museum floor", "footsteps", 4.0, 0.44),
    },
    {
        "scene_id": "scene_05",
        "stage": StoryStage.ESCALATION,
        "start_ms": 22900,
        "end_ms": 28750,
        "segs": [10, 11, 12],
        "desc": "Rule Three: Harsh overhead spotlight isolates an empty marble pedestal missing Exhibit #17; Guard steps back.",
        "shots": [
            {"preset": "museum_empty_plinth", "dur": 5.85, "move": "slow_push_in", "vfx": ["dust_embers", "light_flicker"], "vfx_intensity": 0.70},
        ],
        "hud": {"value": "PLINTH 17", "unit": "", "sub": "RULE 03 · DO NOT SEARCH", "col": "#F4C542"},
        "sfx": ("hollow museum electrical lamp buzz hum", "ambience", 3.5, 0.35),
    },
    {
        "scene_id": "scene_06",
        "stage": StoryStage.ESCALATION,
        "start_ms": 28750,
        "end_ms": 35500,
        "segs": [13, 14, 15],
        "desc": "At 2:46 AM, footsteps echo right behind the walking Guard; he pauses in dread, refuses to turn, and keeps walking.",
        "shots": [
            {"preset": "museum_footsteps_246", "dur": 3.5, "move": "corridor_push", "pause": False, "vfx": ["light_flicker", "dust_embers"], "vfx_intensity": 0.72},
            {"preset": "museum_footsteps_246", "dur": 3.25, "move": "slow_push_in", "pause": True, "vfx": ["camera_shake", "light_flicker", "dust_embers"], "vfx_intensity": 0.80},
        ],
        "hud": {"value": "2:46", "unit": "AM", "sub": "FOOTSTEPS BEHIND YOU", "col": "#EA384C"},
        "sfx": ("heavy slow distant stone footsteps behind echoing", "footsteps", 4.2, 0.55),
    },
    {
        "scene_id": "scene_07",
        "stage": StoryStage.REVELATION,
        "start_ms": 35500,
        "end_ms": 41150,
        "segs": [16, 17],
        "desc": "Inside security room bathed in cyan CRT glare, CAM 04 shows an empty pedestal; Guard freezes and looks up.",
        "shots": [
            {"preset": "museum_security_room", "dur": 5.65, "move": "slow_push_in", "vfx": ["cctv_glitch", "light_flicker"], "vfx_intensity": 0.85},
        ],
        "hud": {"value": "CAM 04", "unit": "", "sub": "DISPLAY EMPTY · LOOK UP", "col": "#EA384C"},
        "sfx": ("cctv security monitor electrical static buzz", "ambience", 3.8, 0.42),
    },
    {
        "scene_id": "scene_08",
        "stage": StoryStage.REVELATION,
        "start_ms": 41150,
        "end_ms": 48750,
        "segs": [18, 19, 20],
        "desc": "Statue stands far down the hallway -> Guard blinks (black eyelid shutter cut) -> statue jumps twice as close!",
        "shots": [
            {"preset": "statue_blink_far", "dur": 3.45, "move": "corridor_push", "vfx": ["light_flicker", "dust_embers"], "vfx_intensity": 0.78},
            {"preset": "statue_blink_mid", "dur": 1.85, "move": "tight_slide", "vfx": ["camera_shake", "red_pulse", "light_flicker"], "vfx_intensity": 0.85},
            {"preset": "statue_blink_near", "dur": 2.30, "move": "slow_push_in", "vfx": ["camera_shake", "red_pulse", "vignette_burn"], "vfx_intensity": 0.92},
        ],
        "hud": {"value": "CLOSER", "unit": "", "sub": "IT MOVES WHEN YOU BLINK", "col": "#EA384C"},
        "sfx": ("heavy grinding stone statue scrape boom impact", "thud", 1.8, 0.62),
    },
    {
        "scene_id": "scene_09",
        "stage": StoryStage.REVELATION,
        "start_ms": 48750,
        "end_ms": 53200,
        "segs": [21, 22],
        "desc": "Guard sprints toward red EXIT door while every statue turns its stone head in unison; wide reveal shows all facing him.",
        "shots": [
            {"preset": "museum_escape_run", "dur": 4.45, "move": "whip_pan_left", "vfx": ["camera_shake", "red_pulse", "vignette_burn"], "vfx_intensity": 0.92},
        ],
        "hud": {"value": "EXIT", "unit": "", "sub": "EVERY STATUE FACING YOU", "col": "#EA384C"},
        "sfx": ("frantic running footsteps and stone heads scraping", "footsteps", 3.2, 0.58),
    },
    {
        "scene_id": "scene_10",
        "stage": StoryStage.ENDING,
        "start_ms": 53200,
        "end_ms": 60400,
        "segs": [23, 24, 25],
        "desc": "Morning sunlight reveals Manager counting 18 statues; silence holds -> disturbing push-in reveals Statue #18 in Guard's uniform -> cut to black.",
        "shots": [
            {"preset": "museum_morning_count", "dur": 4.35, "move": "slow_push_in", "vfx": ["dust_embers"], "vfx_intensity": 0.55},
            {"preset": "statue_uniform_reveal", "dur": 2.85, "move": "slow_push_in", "vfx": ["vignette_burn", "red_pulse"], "vfx_intensity": 0.82},
        ],
        "hud": {"value": "18", "unit": "STATUES", "sub": "MORNING COUNT · UNIFORM", "col": "#EA384C"},
        "sfx": ("ominous low bass sub drop horror sting", "whisper", 1.9, 0.50),
    },
]


def main() -> int:
    if not UPLOADED_WAV.exists():
        raise FileNotFoundError(f"Uploaded audio missing: {UPLOADED_WAV}")

    video_id = "HV-002"
    title = "The Museum Night Shift"
    video_dir = ROOT_DIR / "videos" / "HV-002_the-museum-night-shift"
    out_dir = video_dir / "output"
    audio_dir = video_dir / "assets" / "audio" / "v1"
    clips_dir = video_dir / "assets" / "clips"
    work_dir = video_dir / "work"
    for p in (out_dir, audio_dir, clips_dir, work_dir):
        p.mkdir(parents=True, exist_ok=True)

    sr = 48000
    raw_voice = _load_wav_mono(UPLOADED_WAV, sr)
    total_samples = len(raw_voice)
    total_dur = round(total_samples / sr, 3)

    # Save exact untouched voice copy
    voice_only_path = audio_dir / "narration_voice.wav"
    wavfile.write(str(voice_only_path), sr, np.clip(raw_voice * 32767.0, -32768, 32767).astype(np.int16))

    # Build DirectedNarration & SegmentTimings from real speech timings
    directed_segs: list[NarrationSegment] = []
    timings: list[SegmentTiming] = []
    for s in SEGMENTS_TIMED:
        sn = int(s["seg"])  # type: ignore[arg-type]
        st_ms = int(s["start_ms"])  # type: ignore[arg-type]
        en_ms = int(s["end_ms"])  # type: ignore[arg-type]
        txt = str(s["text"])
        stage: StoryStage = s["stage"]  # type: ignore[assignment]
        em = [EmphasisRule(target=str(w)) for w in s["emph"]]  # type: ignore[attr-defined]
        directed_segs.append(
            NarrationSegment(
                segment_number=sn,
                stage=stage,
                text=txt,
                delivery=DeliverySpec(),
                emphasis=em,
                ambience=AmbienceType.ROOM_TONE,
            )
        )
        timings.append(
            SegmentTiming(
                segment_number=sn,
                scene_number=sn,
                stage=stage,
                text=txt,
                start_ms=st_ms,
                end_ms=en_ms,
                speech_duration_ms=en_ms - st_ms,
                pause_after_ms=0,
                provider="user_supplied_audio",
                voice_id=UPLOADED_WAV.name,
            )
        )

    directed = DirectedNarration(
        story_id=video_id,
        title=title,
        narration_profile=NarrationProfileName.RULES_HORROR,
        target_duration_sec=total_dur,
        segments=directed_segs,
    )

    # Layer subtle restrained museum room ambience (silencing completely from 56.6s -> 58.5s right before final revelation!)
    bed = synthesize_ambience_bed(AmbienceType.ROOM_TONE, total_samples, sr, seed=17) * 0.055
    s_fade0, s_mute0 = int(56.3 * sr), int(56.75 * sr)
    s_mute1 = int(58.50 * sr)
    if s_mute1 < total_samples:
        bed[s_fade0:s_mute0] *= np.linspace(1.0, 0.0, max(1, s_mute0 - s_fade0))
        bed[s_mute0:s_mute1] = 0.0
    mixed = raw_voice.copy() + bed

    # Generate & place scene-locked SFX without ever overpowering narration
    sfx_engine = SoundEffectsEngine()
    sfx_dir = work_dir / "sfx"
    sfx_placements: list[tuple[str, float, str, float, float]] = [
        ("sfx_01_room", 0.1, "quiet museum night hall cold room tone", 4.0, 0.25),
        ("sfx_02_keys", 7.1, "brass keys and paper sheet rustle faint", 1.5, 0.40),
        ("sfx_03_clock", 9.8, "mechanical antique clock ticking midnight", 3.2, 0.42),
        ("sfx_04_carpet_steps", 15.2, "soft muffled footsteps on dark carpeted floor", 3.6, 0.45),
        ("sfx_05_plinth_hum", 23.4, "electrical museum spotlight buzz faint hum", 3.2, 0.32),
        ("sfx_06_behind_steps", 30.8, "heavy distant stone footsteps echoing behind", 2.9, 0.55),
        ("sfx_07_cctv_hum", 35.8, "security CRT monitor static electrical hum", 2.8, 0.42),
        ("sfx_08_stone_scrape", 45.2, "heavy stone scraping across marble floor short", 1.4, 0.65),
        ("sfx_08b_thud", 46.85, "deep hollow stone slam closer shock impact", 1.2, 0.68),
        ("sfx_09_run_steps", 48.95, "frantic running footsteps and rotating stone creak", 3.0, 0.58),
        # Silence deliberately held 56.75s -> 58.50s before final twist, punctuated cleanly after "uniform."
        ("sfx_10_sting", 59.6, "deep dark bass horror reveal sting low", 1.6, 0.52),
    ]
    for cid, st_sec, prompt, dur_s, vol in sfx_placements:
        cat = "footsteps" if "footsteps" in prompt else "tick" if "clock" in prompt else "thud" if "slam" in prompt or "scrape" in prompt or "sting" in prompt else "ambience"
        gen = sfx_engine.generate_sfx(SoundEffectCue(cue_id=cid, prompt=prompt, start_sec=st_sec, duration_sec=dur_s, volume=vol, category=cat), output_dir=sfx_dir)
        sfx_arr = _load_wav_mono(Path(gen.file_path), sr) * vol * 0.42
        i0 = int(round(st_sec * sr))
        if 0 <= i0 < total_samples:
            i1 = min(total_samples, i0 + len(sfx_arr))
            mixed[i0:i1] += sfx_arr[: i1 - i0]

    pre_norm = work_dir / "pre_norm_mix.wav"
    pk = float(np.max(np.abs(mixed))) or 1.0
    if pk > 0.94:
        mixed = mixed / pk * 0.90
    wavfile.write(str(pre_norm), sr, np.clip(mixed * 32767.0, -32768, 32767).astype(np.int16))

    final_audio = audio_dir / "narration_final.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(pre_norm), "-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", str(sr), "-ac", "1", str(final_audio)],
        check=True,
        capture_output=True,
    )

    manifest_path = audio_dir / "timing_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "story_id": video_id,
                "source_audio": str(UPLOADED_WAV),
                "duration_sec": total_dur,
                "sample_rate": 24000,
                "segments": [t.model_dump(mode="json") for t in timings],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Render silent 1080x1920@30fps 2.5D animated museum scenes
    video_provider = VectorHyperFramesVideoProvider()
    scenes: list[SceneSpec] = []
    video_cues: list[VideoClipCue] = []
    hud_cues: list[dict[str, object]] = []
    asset_records: list[AssetTraceRecord] = []

    for s_idx, sb in enumerate(SCENES_BLUEPRINT, 1):
        sid = str(sb["scene_id"])
        st_ms = int(sb["start_ms"])  # type: ignore[arg-type]
        en_ms = int(sb["end_ms"])  # type: ignore[arg-type]
        dur_sc = round((en_ms - st_ms) / 1000.0, 3)

        shots: list[ShotSpec] = []
        for sh_i, sh_cfg in enumerate(sb["shots"], 1):  # type: ignore[arg-type]
            shots.append(
                ShotSpec(
                    shot_id=f"{sid}_shot_{sh_i:02d}",
                    scene_id=sid,
                    shot_order=sh_i,
                    preset=str(sh_cfg["preset"]),
                    camera_movement=str(sh_cfg["move"]),
                    pause_guard=bool(sh_cfg.get("pause", False)),
                    shadow_glance=bool(sh_cfg.get("shadow", False)),
                    door_plaque="GALLERY 4",
                    vfx=list(sh_cfg.get("vfx", [])),
                    vfx_intensity=float(sh_cfg.get("vfx_intensity", 0.78)),
                    duration_sec=float(sh_cfg["dur"]),
                )
            )

        seg_texts = [t["text"] for t in SEGMENTS_TIMED if t["seg"] in sb["segs"]]  # type: ignore[operator]
        sc = SceneSpec(
            scene_id=sid,
            scene_number=s_idx,
            stage=sb["stage"],  # type: ignore[arg-type]
            location_id="museum_main",
            narration_segment_numbers=list(sb["segs"]),  # type: ignore[arg-type]
            narration_text=" ".join(str(x) for x in seg_texts),
            visual_description=str(sb["desc"]),
            character_refs=["security_guard", "museum_manager", "museum_statues"],
            shots=shots,
            duration_sec=dur_sc,
            start_ms=st_ms,
            end_ms=en_ms,
        )

        # Render silent scene clip + inject custom flags into vector config
        clip_path = clips_dir / f"{sid}_v1.mp4"
        rendered_clip, cache_key, was_cached = video_provider.render_scene_clip(
            sc, clip_path, work_root=work_dir / "scene_renders", width=1080, height=1920, fps=30
        )
        sc.assets.silent_clip_path = str(rendered_clip)
        sc.assets.cache_key = cache_key
        scenes.append(sc)
        video_cues.append(VideoClipCue(clip_id=sid, source_path=str(rendered_clip), start_sec=round(st_ms / 1000.0, 3), duration_sec=dur_sc))
        asset_records.append(
            AssetTraceRecord(asset_id=f"{video_id}_{sid}", production_id="prod_museum_01", story_id=video_id, scene_id=sid, asset_type="silent_scene_clip", version=1, file_path=str(rendered_clip), provider="vector_hyperframes_2d", cached=was_cached)
        )

        h_info: dict[str, str] = sb["hud"]  # type: ignore[assignment]
        hud_cues.append(
            {
                "start_sec": round(st_ms / 1000.0, 3),
                "duration_sec": dur_sc,
                "series": "THE MUSEUM NIGHT SHIFT",
                "value": h_info["value"],
                "unit": h_info["unit"],
                "sublabel": h_info["sub"],
                "color": h_info["col"],
            }
        )

    # Captions synchronized to exact bursts + exported SRT & JSON
    captions = build_lower_third_captions(timings, directed_narration=directed, words_per_cue=2)
    export_captions_srt_and_json(captions, out_dir / "captions.srt", out_dir / "captions.json")

    hf = HyperFramesRenderer()
    hf_dir = work_dir / "hyperframes_final"
    hf.write_composition_project(
        hf_dir,
        duration_sec=total_dur,
        video_clips=video_cues,
        captions=captions,
        audio_tracks=[AudioTrackCue(track_id="master_audio", source_path=str(final_audio), start_sec=0.0, duration_sec=total_dur, volume=1.0, track_index=2)],
        hud_cues=hud_cues,
        width=1080,
        height=1920,
        fps=30,
        title=title,
    )

    final_mp4 = out_dir / "final.mp4"
    hf.render_composition(hf_dir, final_mp4, fps=30, quality="looks", workers=8)

    # Deliverable 2: Frame-accurate Silent Visual-Only video track
    silent_mp4 = out_dir / "visual_only_silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-i", str(final_mp4), "-an", "-c:v", "copy", str(silent_mp4)], check=True, capture_output=True)

    # Deliverable 8: Always generate @onelightleft12-style 9:16 Video Cover Page (cover.jpg)
    cover_jpg = out_dir / "cover.jpg"
    hero_clip_sc10 = clips_dir / "scene_10_v1.mp4"
    render_reel_cover_jpg(
        hero_clip_path=hero_clip_sc10 if hero_clip_sc10.exists() else silent_mp4,
        output_jpg_path=cover_jpg,
        title=title,
        series_label="THE MUSEUM NIGHT SHIFT",
        stat_value="18",
        stat_unit="STATUES",
        stat_sublabel="THREE RULES · GALLERY 4",
        badge_text="FULL STORY",
        hook_white="WOULD YOU",
        hook_gold="COUNT THEM?",
        hero_seek_sec=5.35,
    )

    # Deliverable 5: Scene & Shot Breakdown + Script
    lines = ["# The Museum Night Shift — Scene & Shot Breakdown", "", f"- **Total Duration:** {total_dur:.3f} s", f"- **Source Audio:** `{UPLOADED_WAV}` (24 kHz mono, untouched vocal timing)", ""]
    for sc in scenes:
        lines.append(f"## {sc.scene_id} ({sc.start_ms/1000:.2f}s -> {sc.end_ms/1000:.2f}s)")
        lines.append(f"- **Narration:** {sc.narration_text}")
        lines.append(f"- **Visual Direction:** {sc.visual_description}")
        for sh in sc.shots:
            lines.append(f"  - `{sh.shot_id}`: preset=`{sh.preset}`, camera=`{sh.camera_movement}`, dur=`{sh.duration_sec}s`")
        lines.append("")
    (out_dir / "scene_shot_breakdown.md").write_text("\n".join(lines), encoding="utf-8")
    (video_dir / "script.md").write_text("# The Museum Night Shift\n\n" + "\n\n".join(str(s["text"]) for s in SEGMENTS_TIMED) + "\n", encoding="utf-8")

    # Deliverable 7: Layer-3 QC Report
    report = VideoReviewerAgent().inspect_rendered_video(
        production_id="prod_museum_01",
        round_number=1,
        mp4_path=final_mp4,
        hyperframes_dir=hf_dir,
        scenes=scenes,
    )
    qc_md = [
        "# Quality Control Report — The Museum Night Shift",
        "",
        f"- **Approved:** {report.approved}",
        f"- **Score:** {report.score}",
        f"- **Metrics:** `{report.metrics.model_dump_json()}`",
        f"- **Issues:** `{len(report.issues)}`",
        "",
        "## Deliverables",
        f"1. Final MP4: `{final_mp4}`",
        f"2. Silent Visual MP4: `{silent_mp4}`",
        f"3. Mastered Audio Mix: `{final_audio}` (untouched vocal copy: `{voice_only_path}`)",
        f"4. Captions SRT / JSON: `{out_dir / 'captions.srt'}`, `{out_dir / 'captions.json'}`",
        f"5. Scene & Shot Breakdown: `{out_dir / 'scene_shot_breakdown.md'}`",
        f"6. Synchronization Manifest: `{manifest_path}`",
        f"7. QC Report: `{out_dir / 'qc_report.md'}`",
        f"8. Video Cover Page (JPG): `{cover_jpg}`",
    ]
    (out_dir / "qc_report.md").write_text("\n".join(qc_md), encoding="utf-8")

    repo = JsonStudioRepository()
    repo.save_record("reviews", "prod_museum_01", {"reports": [report.model_dump(mode="json")]})
    repo.save_record("scenes", "prod_museum_01", {"scenes": [s.model_dump(mode="json") for s in scenes]})
    res = ProductionJobResult(
        job_id=f"studio_{uuid.uuid4().hex[:10]}",
        production_id="prod_museum_01",
        video_id=video_id,
        title=title,
        status="completed" if report.approved else "failed",
        video_folder=str(video_dir),
        script_path=str(video_dir / "script.md"),
        final_video_path=str(final_mp4),
        cover_image_path=str(cover_jpg),
        review_rounds=1,
        approved_by_qc=report.approved,
        review_score=report.score,
        tts_provider_used="user_supplied_audio",
        sheets_synced=False,
    )
    res.sheets_synced = GoogleSheetsSyncManager().sync_production_summary(res.model_dump(mode="json"))
    repo.save_record("jobs", res.job_id, res.model_dump(mode="json"))
    (video_dir / "meta.json").write_text(
        json.dumps({"video_id": video_id, "title": title, "status": "Ready for Review" if report.approved else "Editing", "duration_sec": total_dur}, indent=2),
        encoding="utf-8",
    )

    print(res.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
