"""Stage 8 Audio Renderer: Synthesizes voice segments, inserts pauses, mixes SFX & ambience, normalizes -14 LUFS."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import wavfile

from schemas.narration import AmbienceType, DirectedNarration, RenderResult, SegmentTiming
from tts.base import StandardizedSegmentAudio, TTSProvider
from tts.sound_effects import SoundEffectCue, SoundEffectsEngine

TARGET_SAMPLE_RATE = 48000


def synthesize_ambience_bed(ambience_type: AmbienceType, n_samples: int, sr: int = TARGET_SAMPLE_RATE, seed: int = 42) -> np.ndarray:
    """Generate dark restrained ambience bed at low baseline level."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, n_samples / sr, n_samples, endpoint=False, dtype=np.float64)
    white = rng.normal(0.0, 1.0, n_samples)
    brown = np.cumsum(white)
    brown -= np.mean(brown)
    if np.max(np.abs(brown)) > 0:
        brown /= np.max(np.abs(brown))

    if ambience_type == AmbienceType.SUB_DRONE:
        bed = 0.65 * np.sin(2.0 * np.pi * 52.0 * t) + 0.35 * brown
    elif ambience_type == AmbienceType.TRAIN_AMBIENCE:
        clack = np.exp(-((t % 1.35) * 9.0)) * np.sin(2.0 * np.pi * 68.0 * t)
        bed = 0.45 * np.sin(2.0 * np.pi * 58.0 * t) + 0.3 * brown + 0.35 * clack
    elif ambience_type == AmbienceType.WIND:
        mod = 0.55 + 0.45 * np.sin(2.0 * np.pi * 0.16 * t)
        bed = 0.55 * brown * mod
    elif ambience_type == AmbienceType.MECHANICAL:
        hum = 0.4 * np.sin(2.0 * np.pi * 60.0 * t) + 0.2 * np.sin(2.0 * np.pi * 120.0 * t)
        bed = 0.6 * hum + 0.35 * brown
    elif ambience_type == AmbienceType.TELEPHONE_RING:
        gate = ((t % 3.2) < 0.75).astype(np.float64)
        tone = 0.5 * (np.sin(2.0 * np.pi * 440.0 * t) + np.sin(2.0 * np.pi * 480.0 * t))
        bed = 0.35 * brown + 0.35 * gate * tone
    else:
        bed = 0.45 * brown

    peak = float(np.max(np.abs(bed))) if len(bed) else 1.0
    return (bed / max(peak, 1e-9)) * 0.4


def _load_wav_mono(path: Path, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    norm_path = path.with_suffix(".48k.wav")
    subprocess.run(["ffmpeg", "-y", "-i", str(path), "-ar", str(sr), "-ac", "1", str(norm_path)], check=True, capture_output=True)
    _, data = wavfile.read(str(norm_path))
    norm_path.unlink(missing_ok=True)
    if np.issubdtype(data.dtype, np.integer):
        return data.astype(np.float64) / float(np.iinfo(data.dtype).max)
    return data.astype(np.float64)


class AudioRenderer:
    """Renders Canonical Narration IR into mastered 48kHz voice + SFX + ambience WAV."""

    def __init__(self, provider: TTSProvider, sample_rate: int = TARGET_SAMPLE_RATE) -> None:
        self.provider = provider
        self.sample_rate = sample_rate

    def render(
        self,
        directed: DirectedNarration,
        output_dir: Path,
        *,
        work_dir: Path | None = None,
        voice_id: str | None = None,
        enable_ambience: bool = True,
        sfx_cues: list[SoundEffectCue] | None = None,
    ) -> RenderResult:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        work_root = work_dir or (output_dir / "work")
        seg_dir = work_root / "segments"
        seg_dir.mkdir(parents=True, exist_ok=True)

        cap_report = self.provider.validate_request(directed, voice_id=voice_id).model_dump()
        synthesized: list[StandardizedSegmentAudio] = []
        voice_chunks: list[np.ndarray] = []
        timings: list[SegmentTiming] = []
        cursor_ms = 0

        for seg in directed.segments:
            raw_path = seg_dir / f"seg_{seg.segment_number:03d}_raw.wav"
            seg_audio = self.provider.generate_segment(seg, raw_path, voice_id=voice_id)
            synthesized.append(seg_audio)

            speech = _load_wav_mono(raw_path, self.sample_rate)
            speech_ms = int(round((len(speech) / self.sample_rate) * 1000))
            pause_samples = int(round((seg.pause_after_ms / 1000.0) * self.sample_rate))
            silence = np.zeros(max(0, pause_samples), dtype=np.float64)

            voice_chunks.append(speech)
            voice_chunks.append(silence)

            timings.append(
                SegmentTiming(
                    segment_number=seg.segment_number,
                    scene_number=seg.segment_number,
                    stage=seg.stage,
                    text=seg.text,
                    start_ms=cursor_ms,
                    end_ms=cursor_ms + speech_ms,
                    speech_duration_ms=speech_ms,
                    pause_after_ms=seg.pause_after_ms,
                    provider=seg_audio.provider,
                    voice_id=seg_audio.voice_id,
                    approximated_controls=seg_audio.approximated_controls,
                    word_timestamps=seg_audio.word_timestamps,
                )
            )
            cursor_ms += speech_ms + seg.pause_after_ms

        voice_track = np.concatenate(voice_chunks) if voice_chunks else np.zeros(self.sample_rate, dtype=np.float64)
        used_provider = synthesized[-1].provider if synthesized else self.provider.get_capabilities().provider_name
        used_voice = synthesized[-1].voice_id if synthesized else (voice_id or "am_onyx")
        return self._mix_master_audio(
            directed=directed,
            voice_track=voice_track,
            timings=timings,
            output_dir=output_dir,
            work_root=work_root,
            enable_ambience=enable_ambience,
            sfx_cues=sfx_cues,
            used_provider=used_provider,
            used_voice=used_voice,
            cap_report=cap_report,
        )

    def align_external_audio(
        self,
        directed: DirectedNarration,
        external_audio_path: Path,
        output_dir: Path,
        *,
        work_dir: Path | None = None,
        enable_ambience: bool = True,
        sfx_cues: list[SoundEffectCue] | None = None,
    ) -> RenderResult:
        """Align Canonical Narration segments & word sweep captions directly onto user-supplied audio."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        work_root = work_dir or (output_dir / "work")
        work_root.mkdir(parents=True, exist_ok=True)

        ext_path = Path(external_audio_path)
        if not ext_path.exists():
            raise FileNotFoundError(f"Custom audio file not found: {ext_path}")

        voice_track = _load_wav_mono(ext_path, self.sample_rate)
        total_ms = max(1000, int(round((len(voice_track) / self.sample_rate) * 1000)))

        # Extract genuine vocal breath pauses from the supplied audio via ffmpeg silencedetect
        sil_res = subprocess.run(
            ["ffmpeg", "-i", str(ext_path), "-af", "silencedetect=noise=-34dB:d=0.20", "-f", "null", "-"],
            capture_output=True,
            text=True,
        )
        pause_midpoints_ms: list[int] = []
        s_start: float | None = None
        for line in sil_res.stderr.splitlines():
            if "silence_start:" in line:
                try:
                    s_start = float(line.split("silence_start:")[1].split()[0])
                except Exception:
                    s_start = None
            elif "silence_end:" in line and s_start is not None:
                try:
                    s_end = float(line.split("silence_end:")[1].split("|")[0].strip().split()[0])
                    mid = int(round(((s_start + s_end) * 0.5) * 1000))
                    if 400 < mid < total_ms - 400:
                        pause_midpoints_ms.append(mid)
                except Exception:
                    pass
                s_start = None

        segs = directed.segments or []
        weights = [max(8.0, len(seg.text) + seg.pause_after_ms * 0.03) for seg in segs]
        total_wt = sum(weights) or 1.0
        boundaries = [0]
        cum = 0.0
        used_pauses: set[int] = set()
        for seg_idx, wt in enumerate(weights[:-1]):
            cum += wt
            est_ms = int(round(total_ms * (cum / total_wt)))
            min_ms = boundaries[-1] + 550
            max_ms = total_ms - (len(weights) - 1 - seg_idx) * 550
            best_p = None
            best_dist = 2400
            for pm in pause_midpoints_ms:
                if pm in used_pauses or pm < min_ms or pm > max_ms:
                    continue
                d = abs(pm - est_ms)
                if d < best_dist:
                    best_dist = d
                    best_p = pm
            chosen = best_p if best_p is not None else max(min_ms, min(max_ms, est_ms))
            if best_p is not None:
                used_pauses.add(best_p)
            boundaries.append(chosen)
        boundaries.append(total_ms)

        timings: list[SegmentTiming] = []
        for idx, seg in enumerate(segs):
            st = boundaries[idx]
            en = boundaries[idx + 1]
            dur_ms = max(450, en - st)
            timings.append(
                SegmentTiming(
                    segment_number=seg.segment_number,
                    scene_number=seg.segment_number,
                    stage=seg.stage,
                    text=seg.text,
                    start_ms=st,
                    end_ms=en,
                    speech_duration_ms=dur_ms,
                    pause_after_ms=0,
                    provider="custom_user_audio",
                    voice_id=ext_path.name,
                    approximated_controls=[],
                    word_timestamps=[],
                )
            )

        return self._mix_master_audio(
            directed=directed,
            voice_track=voice_track,
            timings=timings,
            output_dir=output_dir,
            work_root=work_root,
            enable_ambience=enable_ambience,
            sfx_cues=sfx_cues,
            used_provider="custom_user_audio",
            used_voice=ext_path.name,
            cap_report={"provider_name": "custom_user_audio", "source": str(ext_path)},
        )

    def _mix_master_audio(
        self,
        *,
        directed: DirectedNarration,
        voice_track: np.ndarray,
        timings: list[SegmentTiming],
        output_dir: Path,
        work_root: Path,
        enable_ambience: bool,
        sfx_cues: list[SoundEffectCue] | None,
        used_provider: str,
        used_voice: str,
        cap_report: dict[str, Any],
    ) -> RenderResult:
        total_samples = len(voice_track)

        voice_only_path = output_dir / "narration_voice.wav"
        wavfile.write(str(voice_only_path), self.sample_rate, np.clip(voice_track * 32767.0, -32768, 32767).astype(np.int16))

        mixed = voice_track.copy()
        if enable_ambience:
            amb_type = directed.segments[0].ambience if directed.segments else AmbienceType.ROOM_TONE
            bed = synthesize_ambience_bed(amb_type, total_samples, self.sample_rate) * 0.08
            mixed = mixed + bed

        if sfx_cues:
            sfx_engine = SoundEffectsEngine()
            sfx_dir = work_root / "sfx"
            for cue in sfx_cues:
                gen = sfx_engine.generate_sfx(cue, output_dir=sfx_dir)
                sfx_arr = _load_wav_mono(Path(gen.file_path), self.sample_rate) * cue.volume * 0.45
                start_idx = int(round(cue.start_sec * self.sample_rate))
                if 0 <= start_idx < total_samples:
                    end_idx = min(total_samples, start_idx + len(sfx_arr))
                    mixed[start_idx:end_idx] += sfx_arr[: end_idx - start_idx]

        pre_norm_path = work_root / "pre_norm_mix.wav"
        peak = float(np.max(np.abs(mixed))) if total_samples else 1.0
        if peak > 0.95:
            mixed = mixed / peak * 0.92
        wavfile.write(str(pre_norm_path), self.sample_rate, np.clip(mixed * 32767.0, -32768, 32767).astype(np.int16))

        final_audio_path = output_dir / "narration_final.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(pre_norm_path),
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=7",
                "-ar",
                str(self.sample_rate),
                "-ac",
                "1",
                str(final_audio_path),
            ],
            check=True,
            capture_output=True,
        )

        dir_path = output_dir / "directed_narration.json"
        dir_path.write_text(directed.model_dump_json(indent=2), encoding="utf-8")
        clean_path = output_dir / "clean_narration.json"
        clean_path.write_text(directed.to_clean_narration().model_dump_json(indent=2), encoding="utf-8")
        duration_sec = round(total_samples / self.sample_rate, 3)

        manifest_path = output_dir / "timing_manifest.json"
        manifest_path.write_text(
            json.dumps(
                {
                    "story_id": directed.story_id,
                    "provider": used_provider,
                    "voice_id": used_voice,
                    "duration_sec": duration_sec,
                    "segments": [t.model_dump(mode="json") for t in timings],
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        return RenderResult(
            story_id=directed.story_id,
            provider=used_provider,
            voice_id=used_voice,
            final_audio_path=str(final_audio_path),
            voice_only_audio_path=str(voice_only_path),
            directed_narration_path=str(dir_path),
            clean_narration_path=str(clean_path),
            timing_manifest_path=str(manifest_path),
            duration_sec=duration_sec,
            capability_report=cap_report,
            segment_timings=timings,
        )
