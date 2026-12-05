# Horror Videos — Master Content System (Dark Vector 9:16 Reels)

Single source of truth governing brand identity, storytelling, dynamic narration, stylized 2.5D vector cinematography, typography, sound design, quality control, and cloud synchronization across every Reel produced in this studio.

---

## 1. Visual Brand Identity (`dark-vector-horror-reels`)

- **Aesthetic:** Stylized 2D/2.5D dark geometric vector illustration & atmospheric motion graphics (`1080 x 1920`, `9:16`, `30 fps`, MP4 H.264 / AAC 48 kHz).
- **80/20 Chiaroscuro Palette:**
  - Deep shadow ground (`~80%`): `#070A12` (Void), `#0E1526` (Midnight Slate), `#182236` (Fog Steel).
  - Localized light blooms (`~20%`): `#DDA330` (Protagonist Amber Hoodie), `#F5B942` (Tungsten Practicals), `#7AC7FF` (Phone Screen Bounce), `#DCE9F8` (Moonlight Haze), `#D92B2B` (Crimson Danger / Alert).
- **Zero Slop Rule:** No external AI video generators, no Blender, no generic cyberpunk neons, no stock watermark clutter, no slow title intros before Frame 0.

---

## 2. Five Story Formats (`SCRIPTWRITING_SYSTEM.md`)

1. **Second-Person Immersive Horror** (`second_person_immersive`) — Overnight trains, locked compartments, time-loop dread.
2. **Night-Shift / Rules Horror** (`night_shift_rules`) — Station tunnels, strict handover lists, anomalous levels (`B3`).
3. **Urban Legends & Folklore** (`forbidden_place_legend`) — Misty mountain roads, regional warnings, roadside entities (`Milestone 14`).
4. **Impossible Mysteries** (`impossible_mystery`) — Phantom phone calls, contradictory architectural layouts.
5. **Found Messages & Recordings** (`found_recording`) — Recovered audio cassettes, late-night transcripts, emergency dispatches.

Every story generates **5 distinct hooks**, scores all 5 on Curiosity, Immediate Impact, Originality, Clarity, Emotional Tension, and Retention Potential, checks prior episode originality (`storage/data/stories/` & `videos/`), runs Story Critic cliché stripping, and requires script approval before visual production.

---

## 3. Narration Direction & Audio Mastering

- **Canonical Narration IR (`narration/`):** Stage-aware WPM curves (`112–145 WPM`), deliberate silence gaps (`200ms–1000ms` before reveals/twists), pronunciation lexicons, and emphasized trigger words.
- **Voice Execution (`tts/`):** ElevenLabs primary (`eleven_multilingual_v2`, `JBFqnCBsd6RMkjVDRZzb`) -> automatic Hindi/English fallback (`Kokoro-82M`: `am_onyx` English, `hm_omega` Hindi) only on failure.
- **SFX & Loudness (`tts/sound_effects.py`):** ElevenLabs Sound Generation API primary -> procedural 48 kHz horror SFX fallback, cached under `shared/cache/sfx/`, mastered to `-14.0 LUFS` (`<= -1.0 dBTP`).

---

## 4. Safe Areas, HUD Cards & Typography (`1080 x 1920`)

- **Top-Left Context HUD (`y = 270..380px`, `x = 72px`):** Cream pill (`#F2ECE0`) or dark slate card with pulsing `#D92B2B` indicator dot, monospace clock/location (`3:17 AM · BERTH 32`), and compact status meter (`TORCH 0`).
- **Lower-Third Highlighted Captions (`y = 1280..1440px`):** Bold uppercase outlined sans (`58–66 px`, `7 px` black stroke), 2–4 words per beat synchronized to voiceover timestamps, alternating off-white (`#F4F1EA`) with Crimson Red (`#D92B2B`) and Amber Gold (`#F5B942`) emphasis tokens.

---

## 5. Three-Layer Multi-Agent Studio & Storage

- **Layer 1 (Creative Intelligence):** Director Agent, Story & Hook Agents, Reference Style Agent, Visual Director, Camera Director, Lighting Director, Texture & Environment Director, Animation Director, Narration Director, Sound Director.
- **Layer 2 (Media Execution):** Deterministic 2.5D Vector Scene Engine (`rendering/vector_horror/`) + cached silent `1080x1920` scene clips + ElevenLabs/fallback narration + SFX + HyperFrames `0.10.15` composition (`rendering/hyperframes_renderer.py`).
- **Layer 3 (Quality Control):** `VideoReviewerAgent` inspecting actual rendered MP4 frames (`_read_png_rgb`), `ebur128` loudness, caption safe zones (`hyperframes check --safe-zone=reels`), and bounded 3-round targeted regeneration.
- **Storage:** Local-first JSON (`storage/data/`) + 8-tab Google Sheet (`Horror Videos Tracker`), plus approval-gated Google Drive upload (`Videos/`).


## Lighting, Soft Shading, 3-Plane Depth & Visual Effects System

1. **Character Shading & Contrast (No Harsh Black Face Splits):**
   - Characters are rendered lineless in cool ceramic/chalk tones (`#EDF1F7` / `#F3F5F8`) with subtle facial geometry and clothing separation.
   - Directional face/body shadows use soft curved radial falloff **~1 tone darker** than base skin (`rgba(42, 52, 74, 0.34)` on warm/pale characters, `rgba(26, 32, 46, 0.36)` on stone statues) — **never** pure-black straight `fillRect` half-masks.
   - Ground contact & cast shadows use soft radial ellipses (`alpha ~0.34–0.38`) scaled subtly along the key-light axis.
2. **Three-Plane 2.5D Atmospheric Environments:**
   - **Background plane (`0.35–0.48x` parallax, `blur(5-7px)`):** Architectural context (vaulted ceilings, arched mullioned windows, framed oil paintings with warm brass picture-lamps, distant vitrines, corkboards/lockers) softly defocused to create optical depth.
   - **Action plane (`1.0x` parallax):** Crisp silhouettes, characters, stanchions, clocks, wet cobblestone reflections, volumetric light shafts (`drawLightCone`), and radial practical glows.
   - **Foreground plane (`1.55x` parallax, `blur(9px)`):** Softly out-of-focus foreground pilasters or stanchion edge framing outside safe text zones.
3. **Composable Shot-Level Visual Effects (`ShotSpec.vfx` & `renderVisualEffectsLayer`):**
   - `rain` — diagonal moonlit rain streaks + wet step/cobblestone reflections (exteriors, stormy openings).
   - `camera_shake` / `tremor` — high-frequency directional micro-tremor on camera roll & XY pan (`computeCameraState`, footstep dread, blink jumps, chase).
   - `cctv_glitch` — subtle cyan CRT scanlines, rolling tracking tear bar, and `LIVE FEED` glint (security monitors/surveillance).
   - `light_flicker` — electrical voltage dip and practical lamp instability during tension beats.
   - `dust_embers` — warm illuminated floating dust motes or glowing airborne embers in interior light shafts.
   - `vignette_burn` — pulsing warm-orange/crimson edge film scorch / lens burn for dread climaxes.
   - `red_pulse` — rhythmic heartbeat crimson periphery pulse on sudden terror reveals.
4. **Cover Generation & Editorial Overlay Safe Zones (`1080x1920`):**
   - Every completed video automatically exports `output/cover.jpg` (`1080x1920` MJPEG) via `rendering/cover_generator.py` matching the `@onelightleft12` cover grammar: glowing telemetry header, vertical stack title (white + blood-red accent `#EA384C`), `-2.5deg` yellow highlight pill (`FULL STORY`), and dramatic bottom hook question.
   - Editorial HUD sits at `top: 274px` (below Instagram top UI) and synchronized lower-third captions (`NotoSans-Black 58px`, 2 words per cue, white `#FFFFFF` -> gold `#F4C542` sweep) sit at `top: 1100px`.
