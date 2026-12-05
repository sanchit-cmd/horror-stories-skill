# Workspace Rules — Horror Videos Studio

1. **Locked Aesthetic:** All Reels follow the **Stylized 2.5D Dark Vector & Silhouette Horror** system defined in `.agents/skills/dark-vector-horror-reels/SKILL.md` and `docs/REFERENCE_STYLE_BIBLE.md` (`9:16`, `1080x1920`, `30 fps`, MP4 H.264/AAC 48 kHz). Do not reintroduce Roblox rigs or external paid video APIs.
2. **Code-Generated Composition:** Render all scenes deterministically via `rendering/vector_horror/` (`hf-seek`) and assemble/export strictly through **HyperFrames 0.10.15** (`rendering/hyperframes_renderer.py`). Never introduce Blender or Remotion duplicates.
3. **Storage & Orchestration:** Persist all studio state in local JSON files (`storage/data/`) mirrored to the 8-tab Google Sheet (`Horror Videos Tracker`). Never introduce PostgreSQL, SQLite, Redis, MongoDB, n8n, Zapier, or Make.
4. **Audio Priority:** Always run `ElevenLabs` primary voice & sound generation (`tts/`) first, shifting to Hindi/English local fallback (`kokoro_local` / procedural SFX) only if ElevenLabs fails or credentials are absent.
5. **Approval Gate:** Never upload a Reel to Google Drive until status is `Approved`.
