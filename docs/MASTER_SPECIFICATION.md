# Master Specification — Dark Vector 9:16 Horror Reels Studio

Single unified technical specification uniting storytelling, dynamic narration direction, stylized 2.5D dark vector animation, ElevenLabs voice & SFX execution, HyperFrames rendering, Layer-3 video/audio QC, and JSON/Google Sheets storage.

- **Format:** `1080 x 1920` (`9:16`), `30 fps`, H.264 `yuv420p`, AAC `48 kHz`, `-14 LUFS`.
- **Visual Stack:** `.agents/skills/dark-vector-horror-reels/`, `rendering/vector_horror/` (`hf-seek` deterministic 2D/2.5D canvas engine), `rendering/hyperframes_renderer.py` (HyperFrames `0.10.15`). Zero Blender, zero external AI image/video APIs, zero manual prompting after script approval.
- **Audio Stack:** ElevenLabs primary (`eleven_multilingual_v2` TTS + `/v1/sound-generation` SFX) with automatic Hindi/English `Kokoro-82M` (`am_onyx` / `hm_omega`) & 48 kHz procedural SFX fallback.
- **Storage & Orchestration:** Local JSON (`storage/data/`) mirrored to 8-tab Google Sheets (`Horror Videos Tracker`), FastAPI backend (`api/app.py`), approval-gated Google Drive upload (`scripts/publish_video.py`). Zero n8n/Zapier/Make or SQL/NoSQL database servers.
