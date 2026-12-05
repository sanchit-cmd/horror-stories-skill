"""Layer 2: Media Generation & HyperFrames Composition Execution Layer."""

from __future__ import annotations

from pathlib import Path

from narration.renderer import AudioRenderer
from providers.vector_video import VectorHyperFramesVideoProvider
from rendering.cover_generator import render_reel_cover_jpg
from rendering.hyperframes_renderer import (
    AudioTrackCue,
    HyperFramesRenderer,
    VideoClipCue,
    build_lower_third_captions,
)
from schemas.production import AssetTraceRecord, CreativeSpecPackage, MediaExecutionResult, SceneSpec
from tts.registry import get_tts_provider
from tts.sound_effects import SoundEffectCue, SoundEffectsEngine


class MediaExecutionLayer:
    """Executes Layer-1 specs: silent 2.5D vector scene clips -> ElevenLabs/fallback audio & SFX -> HyperFrames MP4."""

    def __init__(self, *, tts_provider_name: str | None = None, voice_id: str | None = None) -> None:
        self.tts_provider_name = tts_provider_name or "elevenlabs_with_fallback"
        self.voice_id = voice_id
        self.video_provider = VectorHyperFramesVideoProvider()
        self.sfx_engine = SoundEffectsEngine()
        self.hf = HyperFramesRenderer()

    def execute(
        self,
        spec: CreativeSpecPackage,
        video_dir: Path,
        *,
        scene_versions: dict[str, int] | None = None,
        target_regen_scenes: set[str] | None = None,
        audio_version: int = 1,
        external_audio_path: str | Path | None = None,
    ) -> MediaExecutionResult:
        if not spec.director_approved:
            raise PermissionError("Layer 2 refused execution: Director approval missing.")

        versions = {sc.scene_id: (scene_versions or {}).get(sc.scene_id, 1) for sc in spec.scenes}
        audio_dir = video_dir / "assets" / "audio" / f"v{audio_version}"
        work_dir = video_dir / "work"
        clips_dir = video_dir / "assets" / "clips"
        output_mp4 = video_dir / "output" / f"reel_v{max(versions.values(), default=1)}.mp4"

        # 1. Generate narration voiceover (or align user-supplied audio) to obtain exact segment timestamps
        tts = get_tts_provider(self.tts_provider_name)
        audio_renderer = AudioRenderer(provider=tts)
        if external_audio_path:
            narr_res = audio_renderer.align_external_audio(
                spec.directed_narration,
                Path(external_audio_path),
                audio_dir,
                work_dir=work_dir / "audio_work",
                enable_ambience=False,
            )
        else:
            narr_res = audio_renderer.render(
                spec.directed_narration,
                audio_dir,
                work_dir=work_dir / "audio_work",
                voice_id=self.voice_id,
                enable_ambience=False,
            )
        timings_by_seg = {t.segment_number: t for t in narr_res.segment_timings}

        # 2. Align every scene duration cleanly to exact spoken segment duration + generate spot SFX
        aligned_scenes: list[SceneSpec] = []
        sfx_cues: list[SoundEffectCue] = []
        for sc in spec.scenes:
            sc_copy = sc.model_copy(deep=True)
            seg_num = sc_copy.narration_segment_numbers[0] if sc_copy.narration_segment_numbers else sc_copy.scene_number
            timing = timings_by_seg.get(seg_num)
            if timing:
                total_ms = max(900, timing.speech_duration_ms + timing.pause_after_ms)
                sc_copy.start_ms = timing.start_ms
                sc_copy.end_ms = timing.start_ms + total_ms
                sc_copy.duration_sec = round(total_ms / 1000.0, 3)
                if sc_copy.shots:
                    raw_sum = max(0.1, sum(sh.duration_sec for sh in sc_copy.shots))
                    scale = sc_copy.duration_sec / raw_sum
                    for sh in sc_copy.shots:
                        sh.duration_sec = round(max(0.8, sh.duration_sec * scale), 3)
                sfx_cues.append(
                    SoundEffectCue(
                        cue_id=f"sfx_{sc_copy.scene_id}",
                        prompt=sc_copy.effects.sound_effect_prompt,
                        start_sec=round(timing.start_ms / 1000.0, 3),
                        duration_sec=min(sc_copy.duration_sec, sc_copy.effects.sound_effect_duration_sec),
                        volume=0.65,
                        category=sc_copy.effects.sfx_category,
                    )
                )
            aligned_scenes.append(sc_copy)

        # 3. Mix synchronized SFX & dark ambience bed into final 48kHz -14 LUFS narration mix
        if external_audio_path:
            mixed_res = audio_renderer.align_external_audio(
                spec.directed_narration,
                Path(external_audio_path),
                audio_dir,
                work_dir=work_dir / "audio_mix",
                enable_ambience=True,
                sfx_cues=sfx_cues,
            )
        else:
            mixed_res = audio_renderer.render(
                spec.directed_narration,
                audio_dir,
                work_dir=work_dir / "audio_mix",
                voice_id=self.voice_id,
                enable_ambience=True,
                sfx_cues=sfx_cues,
            )

        # 4. Render or retrieve cached silent 2.5D Dark Vector scene MP4 clips
        asset_records: list[AssetTraceRecord] = []
        video_cues: list[VideoClipCue] = []
        for sc in aligned_scenes:
            ver = versions[sc.scene_id]
            clip_path = clips_dir / f"{sc.scene_id}_v{ver}.mp4"
            force = bool(target_regen_scenes and sc.scene_id in target_regen_scenes)
            rendered_clip, cache_key, was_cached = self.video_provider.render_scene_clip(
                sc,
                clip_path,
                work_root=work_dir / "scene_renders",
                width=1080,
                height=1920,
                fps=30,
                force=force,
            )
            sc.assets.silent_clip_path = str(rendered_clip)
            sc.assets.version = ver
            sc.assets.cache_key = cache_key

            asset_records.append(
                AssetTraceRecord(
                    asset_id=f"{spec.production_id}_{sc.scene_id}_v{ver}",
                    production_id=spec.production_id,
                    story_id=spec.story_id,
                    scene_id=sc.scene_id,
                    asset_type="silent_scene_clip",
                    version=ver,
                    file_path=str(rendered_clip),
                    provider=self.video_provider.provider_name,
                    cached=was_cached,
                )
            )
            video_cues.append(
                VideoClipCue(
                    clip_id=sc.scene_id,
                    source_path=str(rendered_clip),
                    start_sec=round(sc.start_ms / 1000.0, 3),
                    duration_sec=sc.duration_sec,
                )
            )

        # 5. Compose silent scene clips + Dynamic Editorial HUD + Sweeping Word Captions + Master Audio in HyperFrames
        captions = build_lower_third_captions(
            mixed_res.segment_timings,
            directed_narration=spec.directed_narration,
            words_per_cue=2,
        )
        total_dur = max(mixed_res.duration_sec, sum(c.duration_sec for c in video_cues))
        base_time_raw = (spec.bible.hud_time or "2:07 AM").strip().split()
        base_val = base_time_raw[0] if base_time_raw else "2:07"
        base_unit = base_time_raw[1] if len(base_time_raw) > 1 else "AM"
        hud_cues: list[dict[str, object]] = []
        series_name = f"{spec.bible.title.upper()} · PART 1"
        for idx, sc in enumerate(aligned_scenes):
            st_sec = round(sc.start_ms / 1000.0, 3)
            dur_sc = round(max(0.4, sc.duration_sec), 3)
            if sc.stage.value in ("climax", "revelation", "ending"):
                color = "#EA384C"
                val = "OPEN" if sc.stage.value == "ending" else base_val
                unit = "" if sc.stage.value == "ending" else base_unit
                sub = "THE DOOR IS OPEN" if sc.stage.value == "ending" else f"{spec.bible.hud_label} · BREACH"
            elif sc.stage.value == "escalation":
                color = "#F4C542"
                val, unit = base_val, base_unit
                sub = f"{spec.bible.hud_label} · NOISE OUTSIDE"
            else:
                color = "#F4F5F7"
                val, unit = base_val, base_unit
                sub = f"{spec.bible.hud_label} · SIGNAL 0"
            hud_cues.append(
                {
                    "start_sec": st_sec,
                    "duration_sec": dur_sc,
                    "series": series_name,
                    "value": val,
                    "unit": unit,
                    "sublabel": sub,
                    "color": color,
                }
            )

        hf_dir = work_dir / "hyperframes_final"
        self.hf.write_composition_project(
            hf_dir,
            duration_sec=total_dur,
            video_clips=video_cues,
            captions=captions,
            audio_tracks=[
                AudioTrackCue(
                    track_id="master_audio",
                    source_path=mixed_res.final_audio_path,
                    start_sec=0.0,
                    duration_sec=total_dur,
                    volume=1.0,
                    track_index=2,
                )
            ],
            hud_cues=hud_cues,
            width=1080,
            height=1920,
            fps=30,
            title=spec.bible.title,
        )
        self.hf.render_composition(hf_dir, output_mp4, fps=30, quality="looks", workers=8)

        # Copy latest output cleanly to output/final.mp4 + generate @onelightleft12-style cover.jpg
        final_mp4 = video_dir / "output" / "final.mp4"
        final_mp4.write_bytes(output_mp4.read_bytes())

        cover_jpg = video_dir / "output" / "cover.jpg"
        hero_clip = Path(video_cues[-1].source_path) if video_cues else final_mp4
        hero_seek = max(0.3, (video_cues[-1].duration_sec if video_cues else 2.0) * 0.45)
        render_reel_cover_jpg(
            hero_clip_path=hero_clip,
            output_jpg_path=cover_jpg,
            title=spec.bible.title,
            series_label=spec.bible.title.upper(),
            stat_value=(spec.bible.hud_time or "3:17 AM").split()[0],
            stat_unit=((spec.bible.hud_time or "3:17 AM").split()[1] if len((spec.bible.hud_time or "").split()) > 1 else ""),
            stat_sublabel=spec.bible.hud_label,
            badge_text="PART 1",
            hero_seek_sec=hero_seek,
        )

        return MediaExecutionResult(
            production_id=spec.production_id,
            video_id=spec.story_id,
            audio_path=mixed_res.final_audio_path,
            voice_only_audio_path=mixed_res.voice_only_audio_path,
            timings_path=mixed_res.timing_manifest_path,
            final_video_path=str(final_mp4),
            cover_image_path=str(cover_jpg),
            hyperframes_project_dir=str(hf_dir),
            captions_count=len(captions),
            tts_provider_used=mixed_res.provider,
            sfx_provider_used="elevenlabs_or_procedural_cached",
            scene_versions=versions,
            asset_records=asset_records,
            total_duration_sec=round(total_dur, 3),
            resolution="1080x1920",
        )
