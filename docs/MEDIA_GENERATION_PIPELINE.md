# Media Generation & Rendering Pipeline

1. **Deterministic 2.5D Vector Engine (`rendering/vector_horror/`):** Pure ES module canvas engine synchronized to `hf-seek` timeline events (`math_utils.mjs`, `vector_cast.mjs`, `vector_environments.mjs`, `scene_player_2d.mjs`).
2. **Scene Caching (`providers/vector_video.py`):** Content-hashes `SceneSpec` parameters into `shared/cache/scenes/scene_<hash>.mp4`, rendering silent `1080x1920 @ 30fps` scene clips once and regenerating only targeted scenes on QC feedback.
3. **HyperFrames Composition (`rendering/hyperframes_renderer.py`):** Composes silent `<video>` scene clips, Cream `#F2ECE0` top-left HUD pill (`#hud-card`), modular `compositions/captions.html` lower-third uppercase highlighted captions (`#F4F1EA` + `#D92B2B` + `#F5B942`), and mastered `48 kHz` audio into `output/final.mp4`.
