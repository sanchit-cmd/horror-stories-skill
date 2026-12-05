"""End-to-end tests for the Stylized 2.5D Dark Vector Horror Reels Studio."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient

from api.app import app
from layers.creative_intelligence import CreativeIntelligenceLayer
from narration.director import NarrationDirector
from narration.renderer import AudioRenderer
from orchestration.production_manager import StudioProductionManager
from providers.vector_video import scene_spec_to_vector_config
from rendering.hyperframes_renderer import HyperFramesRenderer, build_lower_third_captions
from schemas.narration import AmbienceType, NarrationProfileName, SegmentTiming, StoryScriptInput, StoryStage
from schemas.story import JobCreateRequest, StoryCategory
from services.story_critic import StoryCriticService
from services.story_writer import StoryWriterService
from storage.json_repository import JsonStudioRepository
from tts.adapters.fallback import FallbackTTSProvider
from tts.adapters.kokoro_local import KokoroLocalAdapter
from tts.sound_effects import SoundEffectCue, SoundEffectsEngine


def test_story_hooks_critic_and_cliche_removal(tmp_path: Path) -> None:
    writer = StoryWriterService()
    critic = StoryCriticService()
    idea = writer.generate_idea(video_id="HV-901", topic="Sleeper train compartment", category=StoryCategory.SECOND_PERSON_IMMERSIVE)
    hooks = writer.generate_hooks(idea)
    assert len(hooks) == 5
    hook_eval = critic.evaluate_hooks(hooks)
    assert 1 <= hook_eval.selected_hook_number <= 5

    story = writer.write_story(idea, hook_eval.selected_hook_text)
    story.setup += " It felt terrifying and sinister."
    report, cleaned = critic.evaluate_story(story)
    assert report.passed is True
    assert report.revision_applied is True
    assert "terrifying" not in cleaned.setup.lower()


def test_narration_ir_and_elevenlabs_fallback(tmp_path: Path) -> None:
    story_in = StoryScriptInput(
        story_id="HV-902",
        title="Berth 32",
        narration_profile=NarrationProfileName.CINEMATIC_HORROR,
        hook="You wake up at 2:07 AM on a sleeper train stopped in black woods.",
        setup="Outside the barred window, mist drifts slowly across empty rails.",
        climax="Pale fingers slap the frosted door glass.",
        ending="Something whispers behind Berth 32.",
        ambience_hint=AmbienceType.TRAIN_AMBIENCE,
    )
    directed = NarrationDirector().direct(story_in)
    assert len(directed.segments) >= 4
    assert directed.to_clean_narration().text

    # Primary raises (missing key) -> shifts seamlessly to Hindi/English Kokoro fallback
    provider = FallbackTTSProvider()
    res = AudioRenderer(provider=provider).render(directed, tmp_path / "audio")
    assert Path(res.final_audio_path).exists()
    assert res.provider == "kokoro_local"
    assert res.duration_sec > 2.0


def test_hindi_voice_routing() -> None:
    seg = NarrationDirector().direct(
        StoryScriptInput(story_id="HV-HI", raw_text="रात के दो बजे ट्रेन जंगल में रुक गई।")
    ).segments[0]
    cfg = KokoroLocalAdapter().get_voice_settings(seg)
    assert cfg["lang"] == "hi"
    assert cfg["voice_id"] == "hm_omega"


def test_sfx_and_lower_third_captions(tmp_path: Path) -> None:
    sfx = SoundEffectsEngine(cache_dir=tmp_path / "sfx_cache").generate_sfx(
        SoundEffectCue(cue_id="bolt", prompt="brass door latch lock metallic click", start_sec=1.0, duration_sec=1.0),
        output_dir=tmp_path / "sfx_out",
    )
    assert Path(sfx.file_path).exists()
    assert sfx.provider == "procedural_sfx_fallback"

    timings = [
        SegmentTiming(
            segment_number=1,
            scene_number=1,
            stage=StoryStage.HOOK,
            text="You wake up at 2:07 AM locked inside Berth 32.",
            start_ms=0,
            end_ms=3200,
            speech_duration_ms=3000,
            pause_after_ms=200,
            provider="kokoro_local",
            voice_id="am_onyx",
        )
    ]
    caps = build_lower_third_captions(timings, words_per_cue=2)
    assert len(caps) >= 3
    all_colors = [col for c in caps for _, col in c.tokens]
    assert "#F4C542" in all_colors  # Gold sweep highlight (@onelightleft12 style)
    assert any(c.is_emphasis for c in caps)
    assert all(len(c.word_offsets) == len(c.tokens) for c in caps)


def test_json_storage_creative_layer_and_publish_gate(tmp_path: Path) -> None:
    repo = JsonStudioRepository(data_dir=tmp_path / "data")
    repo.save_record("jobs", "job_test", {"job_id": "job_test", "status": "completed"})
    assert repo.load_record("jobs", "job_test")["status"] == "completed"

    writer = StoryWriterService()
    idea = writer.generate_idea(video_id="HV-903", category=StoryCategory.NIGHT_SHIFT_RULES)
    spec = CreativeIntelligenceLayer().build_creative_specification(
        idea=idea,
        script_input=StoryScriptInput(
            story_id="HV-903",
            narration_profile=NarrationProfileName.RULES_HORROR,
            hook="At 1:12 AM, the metro lift stops at Level B3.",
            ending="Someone inside your booth asks for your shift keys.",
        ),
        production_id="prod_903",
    )
    assert spec.director_approved is True
    assert len(spec.agent_task_ids) >= 10
    vec_cfg = scene_spec_to_vector_config(spec.scenes[0])
    assert vec_cfg["width"] == 1080 and vec_cfg["height"] == 1920 and vec_cfg["fps"] == 30

    # Approval gate blocks publish when status != Approved
    vdir = tmp_path / "videos" / "HV-001_gate"
    (vdir / "output").mkdir(parents=True)
    (vdir / "output" / "final.mp4").write_bytes(b"mp4")
    (vdir / "meta.json").write_text(json.dumps({"status": "Ready for Review"}), encoding="utf-8")
    proc = subprocess.run(
        [str(Path(".venv/bin/python").resolve()), "scripts/publish_video.py", str(vdir)],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1
    assert "Blocked upload" in proc.stderr


def test_fastapi_health_endpoint() -> None:
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["style"] == "dark_vector_horror_reels"


def test_hyperframes_composition_check_zero_errors(tmp_path: Path) -> None:
    hf = HyperFramesRenderer()
    proj = tmp_path / "hf_proto"
    timings = [
        SegmentTiming(
            segment_number=1,
            scene_number=1,
            stage=StoryStage.HOOK,
            text="You wake up at 2:07 AM locked inside Berth 32.",
            start_ms=0,
            end_ms=2500,
            speech_duration_ms=2500,
            pause_after_ms=0,
            provider="kokoro_local",
            voice_id="am_onyx",
        ),
        SegmentTiming(
            segment_number=2,
            scene_number=2,
            stage=StoryStage.ENDING,
            text="Something whispers from behind Berth 32.",
            start_ms=2500,
            end_ms=5000,
            speech_duration_ms=2500,
            pause_after_ms=0,
            provider="kokoro_local",
            voice_id="am_onyx",
        ),
    ]
    vec_cfg = {
        "title": "Proto Check",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "duration": 5.0,
        "environment": "train_forest_aerial",
        "shots": [
            {"id": "s1", "preset": "train_forest_aerial", "start": 0.0, "end": 2.5},
            {"id": "s2", "preset": "train_door_reveal", "start": 2.5, "end": 5.0, "entityAtDoor": True},
        ],
    }
    caps = build_lower_third_captions(timings, words_per_cue=2)
    hf.write_composition_project(
        proj,
        duration_sec=5.0,
        vector_config=vec_cfg,
        captions=caps,
        hud_cues=[
            {"start_sec": 0.0, "duration_sec": 2.5, "series": "BERTH 32 · PART 1", "value": "2:07", "unit": "AM", "sublabel": "COACH 4", "color": "#F4F5F7"},
            {"start_sec": 2.5, "duration_sec": 2.5, "series": "BERTH 32 · PART 1", "value": "OPEN", "unit": "", "sublabel": "THE DOOR IS OPEN", "color": "#EA384C"},
        ],
    )
    report = hf.check_composition(proj, safe_zone="reels", no_craft=True)
    assert report["ok"] is True
    assert report["lint"]["errorCount"] == 0
    assert report["layout"]["errorCount"] == 0
    assert report["layout"]["warningCount"] == 0


def test_custom_script_and_external_audio_alignment(tmp_path: Path) -> None:
    from scipy.io import wavfile

    sr = 48000
    t = np.linspace(0.0, 4.0, sr * 4, endpoint=False)
    sig = 0.25 * np.sin(2.0 * np.pi * 220.0 * t)
    # Create clean 450 ms speech silence around 2.0s so silencedetect splits naturally
    sig[int(1.8 * sr) : int(2.25 * sr)] = 0.0
    ext_wav = tmp_path / "custom_voice.wav"
    wavfile.write(str(ext_wav), sr, np.clip(sig * 32767.0, -32768, 32767).astype(np.int16))

    directed = NarrationDirector().direct(
        StoryScriptInput(
            story_id="HV-EXT",
            title="Custom Audio Test",
            hook="Never answer the midnight intercom.",
            ending="Because nobody is downstairs.",
        )
    )
    aligned = AudioRenderer(provider=FallbackTTSProvider()).align_external_audio(
        directed,
        ext_wav,
        tmp_path / "aligned_audio",
        enable_ambience=True,
    )
    assert aligned.provider == "custom_user_audio"
    assert Path(aligned.final_audio_path).exists()
    assert 3.8 <= aligned.duration_sec <= 4.2
    assert len(aligned.segment_timings) == len(directed.segments)
    assert aligned.segment_timings[0].end_ms > 1500
