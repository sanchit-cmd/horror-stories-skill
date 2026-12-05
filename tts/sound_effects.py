"""ElevenLabs Sound Effects (SFX) generator with deterministic procedural WAV fallback."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
from pydantic import BaseModel, Field
from scipy.io import wavfile

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SFX_CACHE_DIR = ROOT_DIR / "shared" / "cache" / "sfx"


class SoundEffectCue(BaseModel):
    cue_id: str
    prompt: str
    start_sec: float = Field(ge=0.0)
    duration_sec: float = Field(default=1.4, ge=0.3, le=10.0)
    volume: float = Field(default=0.72, ge=0.0, le=2.0)
    category: str = "generic"


class GeneratedSoundEffect(BaseModel):
    cue_id: str
    prompt: str
    file_path: str
    duration_sec: float
    provider: str
    cached: bool = False


def synthesize_procedural_sfx(prompt: str, out_wav: Path, duration_sec: float = 1.4, sample_rate: int = 48000) -> Path:
    """Synthesize punchy 48 kHz horror SFX WAV when ElevenLabs API key is absent."""
    n_samples = max(int(sample_rate * duration_sec), int(sample_rate * 0.4))
    t = np.linspace(0.0, duration_sec, n_samples, endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(int(hashlib.md5(prompt.encode("utf-8")).hexdigest()[:8], 16))
    p_low = prompt.lower()

    sig = np.zeros(n_samples, dtype=np.float32)
    if any(k in p_low for k in ("latch", "bolt", "lock", "door", "shutter", "click")):
        thud = np.sin(2 * np.pi * (86.0 - 42.0 * (t / max(0.2, duration_sec))) * t) * np.exp(-t * 9.5)
        clank = rng.normal(0.0, 0.34, n_samples) * np.exp(-t * 16.0)
        metal = np.sin(2 * np.pi * 620.0 * t) * np.exp(-t * 11.0) * 0.24
        sig = 0.7 * thud + 0.45 * clank + metal
    elif any(k in p_low for k in ("tap", "knock", "window", "glass")):
        for kt in (0.08, 0.38, 0.68):
            if kt >= duration_sec - 0.05:
                break
            idx = int(kt * sample_rate)
            seg = min(int(0.16 * sample_rate), n_samples - idx)
            lt = np.linspace(0.0, 0.16, seg, endpoint=False, dtype=np.float32)
            sig[idx : idx + seg] += np.sin(2 * np.pi * 240.0 * lt) * np.exp(-lt * 24.0) * 0.8
    elif any(k in p_low for k in ("footstep", "step", "gravel", "corridor")):
        pos = 0.05
        while pos < duration_sec - 0.1:
            idx = int(pos * sample_rate)
            seg = min(int(0.14 * sample_rate), n_samples - idx)
            lt = np.linspace(0.0, 0.14, seg, endpoint=False, dtype=np.float32)
            sig[idx : idx + seg] += np.sin(2 * np.pi * 92.0 * lt) * np.exp(-lt * 22.0) * 0.6 + rng.normal(0.0, 0.22, seg) * np.exp(-lt * 26.0)
            pos += 0.45
    else:
        freq = 36.0 + 28.0 * np.exp(-t * 2.2)
        sub = np.sin(2 * np.pi * freq * t) * np.exp(-t * 1.4)
        airy = np.convolve(rng.normal(0.0, 0.14, n_samples), np.ones(40, dtype=np.float32) / 40.0, mode="same")
        sig = 0.78 * sub + 0.35 * airy * np.sin(np.pi * np.clip(t / duration_sec, 0, 1))

    peak = float(np.max(np.abs(sig))) if sig.size else 1.0
    if peak > 0:
        sig = (sig / max(peak, 1e-6)) * 0.85
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(out_wav), sample_rate, (sig * 32767.0).astype(np.int16))
    return out_wav


class SoundEffectsEngine:
    """Calls ElevenLabs /v1/sound-generation when key exists; falls back to cached 48 kHz SFX."""

    def __init__(self, api_key: str | None = None, cache_dir: Path | None = None) -> None:
        self.api_key = api_key or os.environ.get("ELEVENLABS_API_KEY", "")
        self.cache_dir = Path(cache_dir or DEFAULT_SFX_CACHE_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def generate_sfx(self, cue: SoundEffectCue, output_dir: Path | None = None) -> GeneratedSoundEffect:
        key_hash = hashlib.sha256(f"{cue.prompt}|{cue.duration_sec:.2f}".encode("utf-8")).hexdigest()[:16]
        cached_wav = self.cache_dir / f"sfx_{key_hash}.wav"
        provider_used = "cache"

        if not cached_wav.exists():
            if self.api_key:
                try:
                    req = urllib.request.Request(
                        "https://api.elevenlabs.io/v1/sound-generation",
                        data=json.dumps({"text": cue.prompt, "duration_seconds": round(float(cue.duration_sec), 2), "prompt_influence": 0.45}).encode("utf-8"),
                        headers={"Content-Type": "application/json", "xi-api-key": self.api_key, "Accept": "audio/mpeg"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        mp3_bytes = resp.read()
                    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                        tmp.write(mp3_bytes)
                        tmp_mp3 = Path(tmp.name)
                    try:
                        subprocess.run(["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "48000", "-ac", "1", str(cached_wav)], check=True, capture_output=True)
                    finally:
                        tmp_mp3.unlink(missing_ok=True)
                    provider_used = "elevenlabs_sfx"
                except Exception:
                    synthesize_procedural_sfx(cue.prompt, cached_wav, duration_sec=cue.duration_sec)
                    provider_used = "procedural_sfx_fallback"
            else:
                synthesize_procedural_sfx(cue.prompt, cached_wav, duration_sec=cue.duration_sec)
                provider_used = "procedural_sfx_fallback"

        final_path = cached_wav
        if output_dir is not None:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            final_path = output_dir / f"{cue.cue_id}.wav"
            shutil.copy2(cached_wav, final_path)

        return GeneratedSoundEffect(
            cue_id=cue.cue_id,
            prompt=cue.prompt,
            file_path=str(final_path),
            duration_sec=cue.duration_sec,
            provider=provider_used,
            cached=(provider_used == "cache"),
        )
