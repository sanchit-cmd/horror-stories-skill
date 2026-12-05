# Video Review, Quality Control & Traceability

- **Inspection Metrics (`agents/reviewer.py`):** `ffprobe` resolution (`1080x1920`) / FPS (`30`) / stream presence, per-second PNG frame decode (`mean_luma`, `luma_std`, `black_frame_ratio <= 0.25`), FFmpeg `ebur128` (`integrated_lufs > -28`), and `hyperframes check --safe-zone=reels`.
- **Targeted Revision Loop (`orchestration/review_loop.py`):** Max 3 rounds; increments only affected scene/audio versions without overwriting prior renders.
- **Requirements Traceability (`REQ-01..REQ-12`):** Every requirement maps cleanly to `services/`, `narration/`, `tts/`, `rendering/`, `agents/`, `layers/`, `orchestration/`, `storage/`, `api/app.py`, and `.agents/skills/dark-vector-horror-reels/`.
