# `@onelightleft12` Style & Motion Breakdown (`rea-video` Reference Analysis)

Inspected directly across 3 public Reels on `@onelightleft12`:
- `DfnAs_AhWS-` (*The 7th Passenger · Part 1*)
- `DfmkvRMsl87` (*Night Bus · Final Part*)
- `Df2SpMOqb4D` (*The 7th Passenger · Final Part*)

---

## 1. Visual Architecture & Color Language
- **Smooth Airbrushed Chiaroscuro:** Soft vertical atmospheric depth gradients (`#070A12`, `#0E1526`, `#182236`) wrapped in deep top & bottom gradient vignettes (`rgba(4,6,10,0.92)`–`0.94`) so upper telemetry HUD and lower captions sit over clean dark space.
- **Minimalist Lineless Geometry:** Symmetrical 1-point corridor walls/seats, warm amber haze shafts at vanishing points, diagonal rain streaks, drifting luminous dust motes, moonlit ripple reflections, and stained paper prop inserts (`FLIGHT 723` manifest).

## 2. Character Style (`vector_cast.mjs`)
- **Wide / Establishing Silhouettes (`stick`):** Clean circular pale-grey head (`#DCE0E6`) with slender cylindrical stick-figure torso/limbs walking through foggy corridors.
- **Close-Up / Tension Busts:** Circular shaded pale-grey head (`#E3E6ED -> #9EA5B2`), thin neck, wide lineless domed coat/jacket (`#373A47`, `#484D5C`, `#DDA330`).
- **Selective Linework & Horror Morphs:** Thin dark outlines strictly on wide white sclera eyes, slanted nervous eyebrows + sweat drop, crescent mirror eyes (`mirror_reveal`), or wide jagged black nightmare grin morph (`grin_horror`).
- **First-Person POV Arms (`drawPOVGripHands`):** Two pale-grey forearms reaching up from bottom frame corners to operate belts, latches, and handles.

## 3. Typography, HUD & Caption Animations (`hyperframes_renderer.py`)
- **Top-Left Editorial HUD (Zero Box Card):**
  - Row 1: Pulsing red dot (`●`) + tiny tracked uppercase series header (`NotoSans-Bold`, `18px`, `0.16em` tracking).
  - Row 2: Large heavy tabular readout (`NotoSans-Black`, `80px`, tight line-height) dynamically color-coded white (`#F4F5F7`) -> warm amber (`#F4C542`) -> coral crimson (`#EA384C`).
  - Row 3: Uppercase tracked sublabel (`16px`) matching readout state (`THE DOOR IS OPEN`).
- **Lower-Third Sweeping Captions (`top: 1120px`, Reels Safe Zone):**
  - `NotoSans-Black` uppercase (`62px` / `66px` punches), `8px` `#07080D` outer stroke + shadow, short `1–3` word chunks.
  - **IN/OUT:** `~85ms` pop-up fade-in (`scale 0.94 -> 1.0`, `y: +10 -> 0`) + `~55ms` clean fade-out (`y: 0 -> -5`).
  - **Word Sweep:** Crisp white `#FFFFFF` words sweep sequentially left-to-right into warm gold `#F4C542` timed inside `capTl` (`compositions/captions.html`).
- **In-Scene Callouts:** Dark pill speech bubbles with thin white border + pointer (`drawSpeechBubble`) and glowing crimson `?` beat interludes (`renderDreadSymbol`).

## 4. Camera Movement & Cut Pacing
- Micro-cuts every `~1.2s–2.6s` synced to narration phrasing.
- Alternating multi-stage zoom punch-ins (Wide aerial/aisle -> POV latch hand close-up -> Rearview/wall mirror eye reveal -> Bust grin horror morph) layered with continuous slow dolly pushes, multi-plane parallax, and gentle handheld drift.

## 5. Custom Script + External Audio Mode
Run any user-provided script + voiceover MP3/WAV directly in this exact style via:
```bash
.venv/bin/python scripts/produce_film.py \
  --title "Your Story Title" \
  --series-label "SERIES NAME · PART 1" \
  --script-file path/to/script.txt \
  --audio-file path/to/voiceover.mp3 \
  --auto-approve
```


## Visual Effects, Shading & Cover Spec Update
- **Character Shading:** Use lineless `@onelightleft12` pale silhouettes (`#EDF1F7`) with curved, soft **1-tone-darker** radial face/torso shading (`rgba(42, 52, 74, 0.34)`); never paint hard half-black `fillRect` masks over faces.
- **3-Plane Parallax & Environmental Contrast:** Pair blurred architectural backdrops (`0.48x`, picture-lamped paintings, mullioned windows, mist haze) + sharp hero plane (`1.0x`) + blurred foreground pilasters/stanchions (`1.55x`, `blur(9px)`).
- **Composable VFX Library (`ShotSpec.vfx`):** Context-driven `rain`, `camera_shake`/`tremor`, `cctv_glitch`, `light_flicker`, `dust_embers`, `vignette_burn`, and `red_pulse` rendered via `renderVisualEffectsLayer` & `computeCameraState` without hurting caption legibility.
- **Cover Artwork (`output/cover.jpg`):** Automatically generated alongside `final.mp4` (`rendering/cover_generator.py`) at `1080x1920`.
