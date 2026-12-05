---
name: dark-vector-horror-reels
description: >-
  Enforces the visual, narrative, audio, and HyperFrames rendering system for
  9:16 Stylized 2.5D Dark Vector Horror Reels (inspired by @anchorlinedigital,
  @afterdark.folklore, and @onelightleft12). Use whenever creating, directing,
  animating, reviewing, or publishing horror Reels in this workspace.
---

# Dark Vector Horror Reels — Production Skill

## 1. Visual Identity & Palette (`@onelightleft12` System Locked)

Every horror Reel produced in this project follows a moody 2.5D Dark Vector chiaroscuro identity modeled directly on `@onelightleft12` Reels (`DfnAs_AhWS-`, `DfmkvRMsl87`, `Df2SpMOqb4D`):

- **Atmosphere & Vignette:** Smooth airbrushed atmospheric depth (`#070A12`, `#0E1526`, `#182236`) wrapped in deep top and bottom gradient vignettes (`rgba(6,8,12,0.94)`) with subtle steel/floor patina, glowing floating motes, diagonal rain streaks, and localized tungsten/crimson light cones.
- **Localized Practical Glow (~20%):** Warm Amber Tungsten (`#F4C542`), Cool Phone/Moon Haze (`#7AC7FF` / `#DCE9F8`), Danger Crimson (`#EA384C`).
- **Characters (Lineless & Minimalist Geometric Vector Hybrids):**
  - *Wide Corridor / Exterior Silhouettes:* Sleek geometric pale-grey circular head (`#DCE0E6`) with minimalist cylindrical stick-figure torso/limbs moving smoothly through atmospheric fog shafts.
  - *Close-Up / Tension Busts:* Circular shaded pale-grey head + thin neck + wide **domed bell-shaped coat/jacket** silhouette (`#363844`, `#585D68`, `#B8BDC4`, or amber `#D99B2C`) with selective outline accents ONLY on eyes, glasses, and mirrors—supporting animated dread eye widens (`sweat drop`) and nightmare grin morphs.
  - *First-Person POV Hands:* Pale-grey stylized arms extending from bottom frame corners to buckle straps, pull brass latches, or turn handles.

## 2. Cinematography, Multi-Stage Zoom Cuts & Pacing Grammar

- **Format:** Strictly `1080 x 1920` (`9:16`), `30 fps`, H.264 `yuv420p`, AAC `48 kHz`.
- **Pacing:** Fast micro-cuts (`~1.2s–2.5s`) paired with continuous camera dolly-ins, POV bobbing, handheld sway, and abrupt multi-stage zoom punch-ins (wide aisle -> sudden mirror/window close-up -> grim reveal bust).
- **Shot Vocabulary:**
  1. `train_forest_aerial` — Elevated moonlit exterior establish (viaduct train/bus with steam, sweeping headlights, foreground telegraph parallax).
  2. `train_corridor_berth` — Symmetrical 1-point corridor / aisle in soft airbrushed haze with stick silhouette walk-cycle & optional dark pill speech bubble (`have a nice day.`).
  3. `train_latch_macro` — First-person POV hands engaging brass latch / buckle beside frosted exterior window slats.
  4. `mirror_reveal` — Sudden close-up crop on rearview / compartment mirror revealing squinting crescent eyes or watcher behind protagonist.
  5. `train_door_reveal` — Domed-bust / crimson doorway crack climax with volumetric red glow, snapped chain, and horror expression/grin morph.
  6. `document_prop` & `dread_symbol` — Stained cream paper manifest/logbook insert or glowing red `?` transition beat.

## 3. IG Reels Safe Areas, Typographic HUD & Sweeping Captions

- **Top-Left Editorial Telemetry HUD (`left: 64px; top: 215px`, zero card box):**
  - Row 1: Pulsing crimson status dot (`●`) + tiny tracked uppercase series header (`NIGHT EXPRESS · PART 1`, `NotoSans-Bold`, `18px`, letter-spacing `0.16em`).
  - Row 2: Large heavy tabular readout (`NotoSans-Black`, `82px`, tight leading) dynamically color-coded by tension (`#F4F5F7` white -> `#F4C542` amber -> `#EA384C` coral crimson) with smaller baseline unit (`PM`, `AM`, `MIN`, `M`).
  - Row 3: Uppercase tracked telemetry sub-label (`17px`, matching readout color, e.g. `TRENCH RAIL · LOCKED`, `THE DOOR IS OPEN`).
- **Sweeping Lower-Third Captions (`top: 1120px`, IG Reels Safe Zone):**
  - `NotoSans-Black` uppercase display text (`64px`, `8px` `#07080D` outer stroke + deep drop shadow), `1–3` words per chunk.
  - **Entrance / Exit:** `~90ms` upward pop fade-in (`scale 0.94 -> 1.0`) and `~65ms` clean fade-out; active spoken words sweep sequentially left-to-right from crisp white (`#FFFFFF`) to **warm gold (`#F4C542`)**.
- Keep all readable text strictly within HyperFrames `--safe-zone=reels` bounds (`y <= 1248 px` bottom margin).

## 4. Narration & Sound Contract

- **Voice (`ElevenLabs` primary -> `Kokoro-82M` Hindi/English fallback):** Conversational, restrained, documentary horror voice driven by **Canonical Narration IR** (`125–142 WPM`, minimal fluff, meaningful silences `350–950 ms` before reveals/twists).
- **Sound Design (`ElevenLabs SFX API` -> procedural 48 kHz SFX fallback):** Tactile spot SFX locked to prop inserts and cuts, subtle `-24 dB` ambience beds (`room_tone`, `sub_drone`, `train_ambience`, `wind`, `mechanical`, `telephone_ring`), mastered to `-14.0 LUFS` (`<= -1.0 dBTP`).

## 5. Required Render Verification

Before marking any scene or Reel complete:
1. Validate with `hyperframes check <dir> --json --safe-zone=reels` (`0` errors, `0` warnings).
2. Extract keyframe snapshots and visually inspect lighting, silhouettes, HUD legibility, and caption placement.
3. Run Layer 3 `VideoReviewerAgent` (`ffprobe` + frame PNGs + `ebur128` LUFS) before delivery or Google Drive upload.


## 6. Shading, 3-Plane Environments, VFX & Cover Deliverable

- **Soft 1-Tone Shading:** Paint pale `@onelightleft12` silhouettes (`#EDF1F7`) with curved **1-tone-darker** radial face/torso falloff (`rgba(42, 52, 74, 0.34)` or `rgba(26, 32, 46, 0.36)`) and soft radial ground ellipses — never pure-black vertical split rectangles on faces.
- **3-Plane Depth & Context:** Pair defocused architectural backdrops (`0.48x` parallax, `blur(5-7px)`, picture-lamped art, windows, atmospheric mist) + sharp action midground (`1.0x`) + soft foreground parallax edge framing (`1.55x`, `blur(9px)`).
- **Story-Driven VFX (`ShotSpec.vfx`):** Use `rain`, `camera_shake`/`tremor`, `cctv_glitch`, `light_flicker`, `dust_embers`, `vignette_burn`, and `red_pulse` via `renderVisualEffectsLayer` & `computeCameraState`.
- **Mandatory `output/cover.jpg`:** Every Reel run must also export and visually verify `output/cover.jpg` (`1080x1920`).
