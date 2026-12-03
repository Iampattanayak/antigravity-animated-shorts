# Stage 6 Workflow: Procedural Python Audio & Mixing

Load this guide when generating SFX, original music, and the final 48 kHz mix in `projects/<name>/audio/`.

---

## 1. Lock Picture Timing First
- `audio/timeline.py` mirrors the story's `FPS = 30`, `TOTAL`, `DUR`, `SHOTS`, `XFADE`, `FLASH`, event timestamps, and camera distance curves (`column_distance()` / `dist_fx()`).
- Lock all timing constants in `src/short/story.ts` before building `mix.wav`. If picture timing changes later, update `timeline.py`, inspect affected cues in `cues.md`, clear stale `audio/_cache/*.npy` entries if needed, and re-run `mix.py`.

## 2. Audio Modules (`templates/audio/` -> `projects/<name>/audio/`)
- `dsp.py`: NumPy/SciPy DSP library (`SR = 48000`, Butterworth/biquad filters, colored/smooth noise, STFT `shape()`, modal synthesis, constant-power `pan()`, `widen()`, synthetic IR reverb `make_ir()` / `convolve_st()`, ITU-R BS.1770-4 loudness meter `integrated`/`momentary`/`short_term`/`lra`/`true_peak`, 24-bit WAV I/O).
- `instruments.py`: Additive/modal synthesizers (brass tuba/horn/stab/soft, glockenspiel, vibraphone, musicbox, triangle, fife, human phrase whistle, field snare + buzz roll, clash cymbal, timpani, brushes, pizzicato pluck, warm stereo pad). Extend with new story-specific instruments as needed.
- `sfx_gen.py`: Procedural SFX generators (stick-slip creak engine, metal clinks/rattle, footsteps/boots, structural flex/groan/snap/crack, water splashes/bubbles/bed, formant-synthesized crowd voices/grunts/murmur/cheer, birds, crickets, breeze, whooshes, impacts).
- `sfx.py`: Event-driven cue table returning `Cue` list timed to `timeline.py` and `render(v_ref)` placing events with distance attenuation, low-pass filtering, and valley IR reverb.
- `music.py`: Original score arranged by story section (no copyrighted melodies), rendered track-by-track with relative `TARGET` LU balance and hall/yard IRs.
- `mix.py`: Master assembler and loudness normalizer.

## 3. Mixing & Loudness Specification (Verified Against `mix.py` & `sfx.py`)
1. **Voice (`voice/voice.wav`, 48 kHz):** Gain-only (`+G` dB at master). No EQ, compression, or pitch shift.
2. **Music Ducking & Section Balance (`+3 dB` standard):**
   - `words.json` drives speech-span ducking (`DUCK_DB = -3.0 dB`, `att = 0.07 s`, `rel = 0.45 s`).
   - Each section is leveled to `MUSIC_TARGET` relative to the voice in that section (e.g., `-9.5` to `-12.0 LU`, implementing the `+3 dB` music standard over the `-13 LU` baseline), plus short `DIPS` (`-2` to `-4 dB`) under quiet sentence endings.
3. **SFX Balance (`-6 dB` event rule):**
   - Every `"event"` cue defines a `naive` loudness (max momentary LU relative to voice stem) and applies `SFX_DB = -6.0` (`applied = naive - 6.0 + extra`).
   - Ambience `"bed"` cues use integrated loudness and are **not** reduced by `-6 dB`.
4. **Master Limiter & Deliverables:**
   - Iteratively scales `voice + music + sfx` to **`-15.0 LUFS` integrated**, with a 4x-oversampled look-ahead limiter capped at **`-1.2 dBTP`** (`CEIL_DBTP`), 48 kHz, stereo, 24-bit.
   - Outputs in `audio/`:
     - `mix.wav` (exact sample count `round(DUR * 48000)`)
     - `stems/` (or `stem_voice.wav`, `stem_music.wav`, `stem_sfx.wav` — organize stems cleanly into `audio/stems/`)
     - `cues.md` (loudness table, per-section speech margins, music map, full SFX cue sheet, FFmpeg `ebur128` cross-check).

