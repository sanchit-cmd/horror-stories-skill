# Horror Videos — Stylized 2.5D Dark Vector Horror Reels Studio

Automated Python + HyperFrames multi-agent horror Reel production studio (`1080 x 1920`, `9:16`, `30 fps`) following `.agents/skills/dark-vector-horror-reels/SKILL.md` and `docs/REFERENCE_STYLE_BIBLE.md`.

## Architecture Overview
- **Content System & Skill:** `.agents/skills/dark-vector-horror-reels/`, `CONTENT_SYSTEM.md`, `SCRIPTWRITING_SYSTEM.md`, `WORKFLOW.md`, `config.json`.
- **Three-Layer Studio:**
  - `layers/creative_intelligence.py` + `agents/` (11 specialist roles + `AgentMessage` communication bus + `ProductionBible` + `SceneSpec`)
  - `layers/media_execution.py` + `rendering/vector_horror/` + `rendering/hyperframes_renderer.py` (Deterministic 2.5D Dark Vector scenes, silent clips, ElevenLabs primary TTS/SFX with Kokoro Hindi/English & procedural SFX fallback, `-14 LUFS` audio mastering, IG-safe cream HUD + lower-third highlighted captions via HyperFrames `0.10.15`)
  - `layers/quality_control.py` + `agents/reviewer/` (Actual MP4 frame/LUFS/safe-zone inspection + max-3-round targeted regeneration)
- **Storage & Cloud Sync:** Local JSON (`storage/data/`) mirrored to the 8-tab Google Sheet (`Horror Videos Tracker`) and approval-gated Google Drive publishing (`scripts/publish_video.py`).

## Quick Commands
- Start FastAPI backend: `.venv/bin/uvicorn api.app:app --host 127.0.0.1 --port 8085`
- Produce a full reviewed Reel: `.venv/bin/python scripts/produce_film.py --topic "Night express compartment" --auto-approve`
- Run test suite: `.venv/bin/pytest -q`
