# Narration System & Audio Mixing

- **Canonical Narration IR (`schemas/narration.py`, `narration/director.py`):** Stage-calibrated WPM (`114–146 WPM`), purposeful dramatic silences (`260–950 ms`), pronunciation lexicon (`Berth 32` -> `Berth thirty-two`), and word emphasis triggers.
- **Voice Fallback Rule (`tts/adapters/fallback.py`):** Always attempts `ElevenLabsAdapter` (`/v1/text-to-speech/{voice_id}/with-timestamps`) first; shifts to Hindi/English `KokoroLocalAdapter` (`am_onyx` English, `hm_omega` Hindi) only upon primary failure.
- **SFX & Loudness (`tts/sound_effects.py`, `narration/renderer.py`):** Calls ElevenLabs `/v1/sound-generation` primary -> cached 48 kHz procedural horror SFX fallback; mixes voice + spot SFX + `-24 dB` ambience beds (`shared/audio/`), mastered via FFmpeg `loudnorm=I=-14:TP=-1.5:LRA=7`.
