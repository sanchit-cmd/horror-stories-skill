# Agent Responsibilities

- **DirectorAgent (`agents/specialists.py`):** Creates `ProductionBible`, breaks script into shots/scenes, resolves specialist `AgentMessage` proposals.
- **StoryWriterService & StoryCriticService (`services/`):** Generates story premises across 5 formats, scores 5 distinct hooks, strips AI clichés, verifies originality against prior episodes.
- **ReferenceStyleAgent (`agents/specialists.py`):** Locks 80/20 chiaroscuro color tokens (`#070A12`, `#DDA330`, `#7AC7FF`, `#D92B2B`) and IG safe zones (`y=268` HUD, `y=1300` captions).
- **VisualDirectorAgent / CameraDirectorAgent / LightingDirectorAgent / TextureEnvironmentAgent / AnimationDirectorAgent:** Configure per-shot 2.5D presets (`train_forest_aerial`, `train_corridor_berth`, `train_latch_macro`, `train_door_reveal`, `metro_concourse_b3`, `mountain_fog_road`, `archive_study_desk`), acting states, practical flicker, and reveal glints.
- **NarrationDirectorAgent & SoundDirectorAgent:** Emit Canonical `DirectedNarration` IR + synchronized `SoundEffectCue` prompts.
- **VideoEditorAgent & VectorHyperFramesVideoProvider:** Manage silent scene caching, `compositions/captions.html`, and final `HyperFrames` MP4 assembly.
- **VideoReviewerAgent (`agents/reviewer.py`):** Inspects actual decoded frames, loudness, and safe-zone compliance; directs targeted single-scene regeneration when needed.
