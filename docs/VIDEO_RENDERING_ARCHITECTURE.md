# Implementation Roadmap & Video Rendering Reference

- **Selected Renderer (`docs/ADR_001_RENDERING_ARCHITECTURE.md`):** Deterministic 2.5D Dark Vector Engine + HyperFrames `0.10.15` (`1080x1920 @ 30fps`, `looks` CRF 16).
- **Storage (`storage/`):** Local JSON source of truth + 8-tab Google Sheets sync (`Videos`, `Stories`, `Productions`, `Agents`, `Scenes`, `Assets`, `Reviews`, `Performance`) + approval-gated Drive upload (`Videos/`).
- **Status:** Full architecture rebuilt cleanly in `/home/sanchitnigam/Horror Videos` with zero legacy Roblox/DB/Blender dependencies.
