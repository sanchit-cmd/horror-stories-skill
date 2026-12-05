# Requirements Traceability Matrix

| Req ID | Capability | Implementing Modules |
|---|---|---|
| `REQ-01` | 5 Horror Story Categories, 5 Hooks, Scoring & Critic | `services/story_writer.py`, `services/story_critic.py`, `SCRIPTWRITING_SYSTEM.md` |
| `REQ-02` | Dynamic Narration IR & Stage Profiles | `narration/director.py`, `narration/profiles.py`, `schemas/narration.py` |
| `REQ-03` | ElevenLabs Primary TTS + Hindi/English Kokoro Fallback | `tts/adapters/elevenlabs.py`, `tts/adapters/fallback.py`, `tts/adapters/kokoro_local.py` |
| `REQ-04` | ElevenLabs Sound Generation + Cached 48 kHz SFX Fallback | `tts/sound_effects.py`, `narration/renderer.py` |
| `REQ-05` | Reference Style Bible & Workspace Consistency Skill | `docs/REFERENCE_STYLE_BIBLE.md`, `.agents/skills/dark-vector-horror-reels/SKILL.md` |
| `REQ-06` | Stylized 2.5D Dark Vector Visual Engine (`hf-seek`) | `rendering/vector_horror/*.mjs`, `providers/vector_video.py` |
| `REQ-07` | HyperFrames `0.10.15` Composition, Cream HUD & Lower-Third Captions | `rendering/hyperframes_renderer.py`, `docs/ADR_001_RENDERING_ARCHITECTURE.md` |
| `REQ-08` | Three-Layer Multi-Agent Architecture & Message Bus | `layers/*.py`, `agents/specialists.py`, `orchestration/production_manager.py` |
| `REQ-09` | Actual MP4/Audio/Safe-Zone QC & Bounded 3-Round Revision | `agents/reviewer.py`, `orchestration/review_loop.py` |
| `REQ-10` | Local JSON Storage + 8-Tab Google Sheets Sync (No DB) | `storage/json_repository.py`, `storage/sync_manager.py`, `config.json` |
| `REQ-11` | FastAPI Server & CLI Entrypoints (No n8n/Blender) | `api/app.py`, `scripts/new_video.py`, `scripts/produce_film.py`, `scripts/publish_video.py` |
