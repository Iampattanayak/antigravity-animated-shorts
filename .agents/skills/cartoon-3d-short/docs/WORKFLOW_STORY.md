# Stage 1–4 Workflow: Research, Script, Voice Sync & Shot Planning

Load this guide during story ideation, scripting, narration alignment, and `story.ts` timeline planning.

---

## Stage 1: Topic Research & Fact Verification
1. Use web search (`search_web` or user-provided material) to locate reliable primary/secondary sources for the topic.
2. Verify all dates, places, names, numbers, and causal mechanisms. Never invent historical or scientific facts.
3. Distill:
   - **One surprising central fact** (the paradox/hook).
   - **One visual physical cause-and-effect chain** (something the 3D camera and 2D characters can show literally).
   - **One everyday analogy** that explains the mechanism in plain spoken language.
4. Record all verified facts and source URLs/citations at the top of `projects/<name>/SCRIPT.md`.

## Stage 2: Original Script (`SCRIPT.md`)
- **Duration & Pacing:** Target **55–70 s** at **~3.7 words/s** (range `3.5–4.1` wps, roughly **205–260 words**). Calculate `target_duration ≈ word_count / 3.7`.
- **Voice Start/End:** Voice begins at frame `1–4`; the short ends cleanly on the final word (no intro, logo, CTA, or outro).
- **No Captions Default:** Do not add burned-in captions or on-screen text labels unless the user explicitly asks.
- **Eight-Beat Structure:**
  1. **HOOK** (10–16 words): Paradox stated as fact in sentence 1, no setup.
  2. **SETTING** (1–2 lines): Year, place, concrete numbers, present tense.
  3. **ACTION / ESCALATION** (3–4 beats): Stakes climb step-by-step; characters react/doubt/laugh.
  4. **SNAP**: The unexpected failure, climax, or reversal.
  5. **COMEDIC REACTION**: Concise factual/situational deadpan beat (e.g., `"Luckily ... / Unluckily ..."`).
  6. **EXPLANATION**: Pivot (`"You see,"`) into the physical/scientific mechanism via an everyday analogy.
  7. **CONSEQUENCE**: The real-world rule, invention, or aftermath it caused.
  8. **CALLBACK**: Short ironic closing twist echoing the opening.
- **Show, Don't Narrate:** Never state in narration what the viewer already sees on screen; let props and expressions carry jokes.
- Save `projects/<name>/SCRIPT.md` containing: Title, Logline, Verified Facts, Sources, Narration text, Expected Duration, Word Count, Character List, and Visual Storytelling Notes. (See `templates/SCRIPT_example.md`.)

## Stage 3: Narration & Word-Level Synchronization
1. **Acquire `voice/voice.wav` (48 kHz WAV):**
   - Prefer user-supplied recording (`voice.wav`) OR a free/local TTS engine (e.g., Piper TTS, Kokoro, Coqui, edge-tts if online/permitted, or OS speech synthesis converted via FFmpeg to 48 kHz mono/stereo WAV).
   - Keep tone steady, clear, and consistent (~3.7 wps, minimal gaps > 0.25 s).
2. **Generate `voice/words.json`:**
   - Format: array of `{"w": "<word>", "s": <start_sec>, "e": <end_sec>}` (matching `templates/audio/mix.py` and `timeline.py`).
   - Use any local speech-to-text/forced-alignment tool (e.g., `faster-whisper` word timestamps, WhisperX, Vosk) OR `python scripts/align_words.py` to bootstrap/validate timings against an existing transcript or STT JSON.
   - Manually inspect and correct inaccurate word timestamps (especially punch words, impacts, and expression swaps).
3. **Lock the Timeline:**
   - Once `voice.wav` and `words.json` are finalized, `TOTAL = Math.ceil(duration_sec * 30)` frames at 30 fps.
   - Every visual reaction (expression swap, blink conceal, camera punch, impact kick) lands **0–3 frames before its target word** (`LEAD = 2 / FPS`).

## Stage 4: Shot Plan (`PLAN.md` & `src/short/story.ts`)
1. Copy `templates/bridge/` to `projects/<name>/src/short/` (handled by `scripts/init_project.py`).
2. Save a human-readable storyboard `projects/<name>/PLAN.md` listing each shot's ID, frame range `[a, b)`, location, lighting (`day`/`golden`), camera framing, DOF, foreground props, character actions, and audio cues.
3. Implement `story.ts` preserving the core exported structures:
   - `FPS = 30`, `TOTAL`, `SHOTS` (`{ id, a, b, light, crowd, tau, ... }`)
   - `XFADE`: 6–8 frame crossfades only on place/time transitions.
   - `FLASH_AT`: optional 4-frame white flash after the hook (`[1, 0.75, 0.45, 0.2]`).
   - `CAMS`: keyframe list per shot `{ f, dur?, cut?, s: f => Shot }` using:
     - `glide(u)` symmetric smootherstep (`18–40` frames; keep `dur >= 0.075 * move_px_720p` so peak <= 25 px/f).
     - `cut: true` for reframes > 50% frame width or > 40% zoom.
     - `pushK()` + `dolly()` / `zoom()` so **every hold creeps** (`0.15–0.35%/f`, `0.6%/f` on punch words).
     - `rolled()` (`4–5 deg`, `0.07 rad`) on dramatic beats.
   - `KICKS` + `kickAt()`: 7-frame alternating-sign impact shakes (`[t0_sec, gain]`).
   - `DOF` + `dofAt()`: `cInf` (`10–16` for CU/MS/inserts, `5–7` mild, `0` for wides/aerials) + `focus` world-point callback.
   - `FOREGROUND`: near framing props visible only inside `[a, b)` of their own shot (`0.3–0.5x` focus distance, covering 10–25% of a frame edge without obstructing faces).

