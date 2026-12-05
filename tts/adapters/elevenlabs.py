"""ElevenLabs REST TTS provider adapter (primary voice engine)."""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import tempfile
import urllib.request
import wave
from pathlib import Path
from typing import Any

from schemas.narration import DirectedNarration, NarrationSegment, StoryStage
from tts.base import StandardizedSegmentAudio, TTSProvider, VoiceInfo
from tts.capabilities import CapabilityComparisonReport, TTSCapabilities, compare_ir_to_capabilities

STAGE_STABILITY_MAP = {
    StoryStage.HOOK: (0.58, 0.78, 0.16),
    StoryStage.SETUP: (0.62, 0.78, 0.12),
    StoryStage.ESCALATION: (0.48, 0.80, 0.22),
    StoryStage.REVELATION: (0.42, 0.82, 0.28),
    StoryStage.ENDING: (0.55, 0.82, 0.18),
}


class ElevenLabsAdapter(TTSProvider):
    """Translates Canonical Narration IR into ElevenLabs API speech with word timestamps when available."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        default_voice: str | None = None,
    ) -> None:
        self.api_key = api_key or os.environ.get("ELEVENLABS_API_KEY", "")
        self.model = model or os.environ.get("TTS_MODEL", "eleven_multilingual_v2")
        self.default_voice = default_voice or os.environ.get("TTS_VOICE", "JBFqnCBsd6RMkjVDRZzb")

    def get_capabilities(self) -> TTSCapabilities:
        return TTSCapabilities(
            provider_name="elevenlabs",
            ssml=False,
            speaking_rate=True,
            pitch=False,
            volume=False,
            word_emphasis=False,
            emotion=True,
            multiple_voice_styles=True,
            pronunciation_dictionaries=True,
            word_timestamps=True,
            streaming_audio=True,
            voice_consistency=True,
            native_sample_rate=44100,
        )

    def get_available_voices(self) -> list[VoiceInfo]:
        return [
            VoiceInfo(voice_id="JBFqnCBsd6RMkjVDRZzb", name="George (Storyteller)", language="en-US", gender="male"),
            VoiceInfo(voice_id="onwK4e9ZLuTAKqWW03F9", name="Daniel (Deep Calm)", language="en-GB", gender="male"),
        ]

    def get_voice_settings(self, segment: NarrationSegment, voice_id: str | None = None) -> dict[str, Any]:
        stability, similarity, style_val = STAGE_STABILITY_MAP[segment.stage]
        speed = round(max(0.75, min(1.2, segment.delivery.target_wpm / 140.0)), 3)
        text = segment.text
        for pron in segment.pronunciation:
            text = re.sub(rf"\b{re.escape(pron.term)}\b", pron.spoken_as, text, flags=re.IGNORECASE)
        return {
            "voice_id": voice_id or self.default_voice,
            "model_id": self.model,
            "text": text,
            "voice_settings": {
                "stability": stability,
                "similarity_boost": similarity,
                "style": style_val,
                "use_speaker_boost": True,
                "speed": speed,
            },
        }

    def validate_request(self, directed: DirectedNarration, voice_id: str | None = None) -> CapabilityComparisonReport:
        return compare_ir_to_capabilities(directed, self.get_capabilities())

    def generate_segment(
        self,
        segment: NarrationSegment,
        output_path: Path,
        voice_id: str | None = None,
    ) -> StandardizedSegmentAudio:
        if not self.api_key:
            raise RuntimeError("ElevenLabsAdapter requires ELEVENLABS_API_KEY.")
        settings = self.get_voice_settings(segment, voice_id=voice_id)
        vid = settings["voice_id"]
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps"
        body = {
            "text": settings["text"],
            "model_id": settings["model_id"],
            "voice_settings": settings["voice_settings"],
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "xi-api-key": self.api_key},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode("utf-8"))

        mp3_bytes = base64.b64decode(payload["audio_base64"])
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp.write(mp3_bytes)
            tmp_mp3 = Path(tmp.name)

        try:
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "24000", "-ac", "1", str(output_path)],
                check=True,
                capture_output=True,
            )
        finally:
            tmp_mp3.unlink(missing_ok=True)

        with wave.open(str(output_path), "rb") as wf:
            duration_ms = int(round((wf.getnframes() / wf.getframerate()) * 1000))

        return StandardizedSegmentAudio(
            segment_number=segment.segment_number,
            audio_path=str(output_path),
            sample_rate=24000,
            duration_ms=duration_ms,
            provider="elevenlabs",
            model=self.model,
            voice_id=vid,
            applied_controls=["speaking_rate", "emotion", "word_timestamps"],
            approximated_controls=["pitch", "volume", "word_emphasis"],
            provider_payload=settings,
            word_timestamps=payload.get("alignment"),
        )
