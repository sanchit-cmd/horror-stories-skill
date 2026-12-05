# Production & Approval Workflow

1. **Create Video Project (`Idea`):**
   ```bash
   python3 scripts/new_video.py --title "The 3:17 AM Compartment Note" --subgenre "Second-Person Immersive" --summary "..."
   ```
   Creates isolated `videos/HV-XXX_<slug>/` and appends row in Google Sheet `Videos`.
2. **Generate Script & Obtain Human Approval (`Scripting`):**
   - Generate premise -> 5 hooks -> top-scored hook -> 5-beat horror script -> Story Critic pass.
   - Hold at human script approval before visual/audio production unless `--auto-approve` is supplied for automated studio runs.
3. **Produce Reviewed Reel (`Generating Assets` -> `Editing` -> `Ready for Review`):**
   ```bash
   .venv/bin/python scripts/produce_film.py --topic "Night train berth 32" --format "Reel (9:16)"
   ```
   Executes Layer 1 (Creative Intelligence) -> Layer 2 (2.5D Dark Vector Silent Clips + ElevenLabs/Fallback Narration + SFX + HyperFrames Composition) -> Layer 3 (Actual MP4 Video/Audio QC + Bounded Targeted Revision Loop).
4. **Publish Approved Final MP4 to Google Drive (`Approved` -> `Uploaded`):**
   - Google Sheet `Status` (`Videos!E...`) or `meta.json` must read `Approved`.
   ```bash
   python3 scripts/publish_video.py videos/HV-001_the-3-17-am-compartment-note
   ```
   Uploads `output/final.mp4` into Google Drive `Videos` (`1N1njXMwQMpGQnOD3_JCHyYeDA_GmGF2L`) and updates the tracker sheet link and dates.
