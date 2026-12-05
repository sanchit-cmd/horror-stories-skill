"""Persistent narrator identity config and delivery settings."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from schemas.narration import NarrationProfileName

ROOT_DIR = Path(__file__).resolve().parent.parent
NARRATOR_IDENTITY_PATH = ROOT_DIR / "shared" / "branding" / "narrator_identity.json"


class NarratorIdentityConfig(BaseModel):
    label: str = "Calm Documentary Horror Storyteller"
    primary_provider: str = "elevenlabs"
    fallback_provider: str = "kokoro_local"
    elevenlabs_voice_id: str = "JBFqnCBsd6RMkjVDRZzb"
    fallback_voice_id: str = "am_onyx"
    profile_name: NarrationProfileName = NarrationProfileName.CINEMATIC_HORROR
    voice_settings: dict[str, Any] = Field(
        default_factory=lambda: {"stability": 0.56, "similarity_boost": 0.80, "style": 0.20, "use_speaker_boost": True, "speed": 1.0}
    )
    pronunciation_lexicon: dict[str, str] = Field(
        default_factory=lambda: {"Berth 32": "Berth thirty-two", "Level B3": "Level B three", "2:07 AM": "two oh seven A M"}
    )


def load_narrator_identity(path: Path | None = None) -> NarratorIdentityConfig:
    target = path or NARRATOR_IDENTITY_PATH
    if target.exists():
        return NarratorIdentityConfig.model_validate(json.loads(target.read_text(encoding="utf-8")))
    identity = NarratorIdentityConfig()
    save_narrator_identity(identity, target)
    return identity


def save_narrator_identity(identity: NarratorIdentityConfig, path: Path | None = None) -> Path:
    target = path or NARRATOR_IDENTITY_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(identity.model_dump_json(indent=2), encoding="utf-8")
    return target
