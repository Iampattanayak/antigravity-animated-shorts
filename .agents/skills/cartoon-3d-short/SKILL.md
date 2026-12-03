---
name: cartoon-3d-short
description: Creates original cinematic 55-70 second vertical animated story shorts using Three.js, Remotion, 2D illustrated cartoon characters, colourful 3D environments, narration, original synthesized sound and automated visual quality checks. Use when creating animated educational, historical, science or storytelling shorts in the 2D-characters-in-a-3D-world style.
---

# Cartoon 3D Story Short (`three.js` + Remotion)

Produce original 55-70 s vertical (9:16, 30 fps, 1080x1920 base -> 1440x2560 2K export) animated story shorts using a **hybrid 2D-characters-in-a-3D-world** engine: flat Canvas2D bean-head cartoon billboards lit by scene light, placed inside a procedural 3D town/world with black ink outlines, thin-lens depth of field, gliding cameras, synthesized SFX, ducked original score, and automated QA. Runs 100% locally with no paid AI video-generation APIs.

**Proven baseline:** *The Bridge That Fell for a Song* (`templates/bridge/`, `templates/audio/`). Start every new short from those templates inside an isolated `projects/<name>/` workspace — never overwrite `templates/`.

**Attribution & Reference Rules:**
- Code & docs are MIT (Original engine Copyright (c) 2026 Mr omi; Antigravity port by Akash Pattanayak).
- `references/STYLE_BIBLE.md` and `references/reports/*.md` are quantitative style specifications. Any local study frames/sheets are strictly private study material: **never upload, publish, or copy another creator's script, characters, shots, or channel name.** Every production must be original.

## Production Rules (Defaults Unless User Overrides)
- **Format:** 9:16 vertical, 30 fps, 55-70 s (~3.7 words/s), voice starts at frame 1-4, ends on the last word.
- **No captions or on-screen labels** unless the user explicitly asks for them.
- **Language & Voice:** English by default, steady narrator tone, free/local TTS or user-supplied recording (`voice.wav` 48 kHz + hand-verified `words.json`).
- **Audio Mix:** Music `+3 dB` standard (section targets `-9.5` to `-12.0 LU` relative to voice after `-3 dB` speech ducking), SFX `-6 dB` (`applied = naive - 6 + extra`), voice gain-only, mastered to `-15.0 LUFS` / `<= -1.2 dBTP` at 48 kHz.
- **Final Export:** 2K vertical `1440x2560` (`--scale 1.3333`), H.264, `--crf 16`, muxed via FFmpeg with `-map 0:v:0 -map 1:a:0`.
- **Save after every major phase.** Keep all reports (`SCRIPT.md`, `PLAN.md`, `cues.md`, `qa/REPORT.md`) as actual files in the project folder.

## Progressive Disclosure (Load Only What the Current Stage Needs)
Do not load all `references/reports/` or full template files upfront. Load stage guides on demand:
1. **Story, Voice & Shot Plan (`SCRIPT.md`, `words.json`, `story.ts`):** Read [WORKFLOW_STORY.md](./docs/WORKFLOW_STORY.md) and [STYLE_BIBLE.md](./references/STYLE_BIBLE.md).
2. **3D World, Props & 2D Characters:** Read [WORKFLOW_WORLD_CAST.md](./docs/WORKFLOW_WORLD_CAST.md). Load specific reports (`characters.md`, `lighting.md`, `textures.md`, `motion.md`, `outlines.md`, `depth.md`, `grade.md`) in [references/reports/](./references/reports/) only when tuning that subsystem.
3. **Audio Synthesis & Mixing:** Read [WORKFLOW_AUDIO.md](./docs/WORKFLOW_AUDIO.md).
4. **Look-Checks, Rendering Profiles & QA:** Read [WORKFLOW_RENDER_QA.md](./docs/WORKFLOW_RENDER_QA.md).

## End-to-End Execution Pipeline

### Stage 0: Environment & Project Setup
1. Verify local runtime & disk space: `python scripts/check_env.py` (or check Node, Python, FFmpeg, Chrome, and `REMOTION_TMP`).
2. Scaffold an isolated project: `python scripts/init_project.py <project-name>` -> creates `projects/<project-name>/` with `src/short/` (copied from `templates/bridge/`), `audio/` (from `templates/audio/`), `voice/`, `assets/`, `out/`, `final/`.

### Stage 1: Topic Research & Original Script (`SCRIPT.md`)
- Use web search to verify dates, names, locations, and physical cause/effect from reliable primary/secondary sources. Cite sources in `SCRIPT.md`.
- Identify one surprising central fact + one everyday physical analogy.
- Write an original 8-beat script (~205-260 words for 55-70 s at ~3.7 wps): **Hook -> Setting -> Escalation (3-4 beats) -> Snap -> Comedic Reaction -> Explanation (analogy) -> Consequence -> Callback Twist**.
- Never narrate what is already obvious on screen. Save `SCRIPT.md` and get user confirmation if desired before locking narration.

### Stage 2: Narration & Word Alignment (`voice/voice.wav`, `voice/words.json`)
- Accept user-recorded audio OR generate locally with an available free/local TTS tool (converting to 48 kHz mono/stereo WAV).
- Generate `words.json` (`[{"w": "word", "s": 0.12, "e": 0.41}, ...]`) using an available local speech-to-text/alignment tool or [align_words.py](./scripts/align_words.py), and verify/correct timestamps manually.
- **Lock timing:** Visual reactions land **0-3 frames** before their spoken word (`LEAD = 2 / 30`). Any later duration/timing change requires re-checking `story.ts` and regenerating audio.

### Stage 3: Shot Plan (`src/short/story.ts`) & `PLAN.md`
- Design `SHOTS`, `XFADE`, `FLASH_AT`, `CAMS`, `KICKS`, `DOF`/`dofAt`, and `FOREGROUND`.
- Hard cuts on big reframes; symmetric `smootherstep` glides (`18-40` frames, peak <= 25 px/f at 720p); continuous creeping push-ins on every hold (no static hold >= 4 f); 4-5 deg rolls on emphasis beats; 7-frame alternating-sign `KICKS` on impacts.

### Stage 4: Story-Specific World, Characters & Post
- Adapt `build.ts`, `paint.ts`, `world.ts`, `lights.ts`, `toon.ts`, `cast.ts` for the new story's setting, props, and characters — do not merely swap 1-2 props in the bridge town.
- Preserve the core engine contracts: `NOINK` layer for cards/sky/clouds/smoke, `twoTone()` + `untone()` in `shade.ts`, `cardShade()` + `blobMaterial()` in `cardshade.ts`, `Pen` 600x1000 canvas (`soles` at `y = 975`), and the exact `EffectComposer` order:
  `ink -> lens pre -> lens main -> bloom -> NEUTRAL tone map -> grade` (`MSAA 4`, grain OFF).

### Stage 5: Low-Cost Look-Checks (Draft Profile)
- Set `REMOTION_TMP` to a drive with sufficient free space (>= 5 GB recommended).
- Render key frame stills once per bundle using [render_stills.mjs](./scripts/render_stills.mjs) (`--profile draft --scale 0.5`).
- Optionally build side-by-side contact sheets with [sbs_sheet.py](./scripts/sbs_sheet.py).
- Visually inspect the rendered stills for camera composition, character proportions, readable signs/props, ink lines, shadows, and DOF. If subagents are available, delegate isolated module fixes by file ownership (`cam`, `world`, `mat`, `char`, `post`) and merge with [merge_sandboxes.py](./scripts/merge_sandboxes.py); otherwise work sequentially and run `npx tsc --noEmit` after edits.

### Stage 6: Procedural Audio Production (`audio/`)
- Lock `story.ts` timing constants and mirror them into `audio/timeline.py`.
- Author event-driven SFX cues in `audio/sfx.py` (`sfx_gen.py`) and original section-aware score in `audio/music.py` (`instruments.py`).
- Run `python audio/mix.py` -> outputs `mix.wav` (48 kHz, exact duration), stems (`stem_voice.wav`, `stem_music.wav`, `stem_sfx.wav`), and `cues.md`.

### Stage 7: Render, Mux & Automated QA (`out/qa/REPORT.md`, `final/final.mp4`)
- Render video with [render_video.mjs](./scripts/render_video.mjs) (`--profile final` for 1440x2560 H.264 CRF 16 `--scale 1.3333`; use `--profile balanced` or `--frames a-b` on constrained hardware).
- Verify video and audio stream durations match before muxing with FFmpeg (`-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k`).
- Extract shot metadata with [extract_shots.py](./scripts/extract_shots.py) and run [qa_short.py](./scripts/qa_short.py) to check every frame (black, white, frozen >= 12 f, unplanned pops), ebur128 loudness, silences, and generate 2 s contact sheets + `out/qa/REPORT.md`.
- Inspect contact sheets visually, fix any detected issues, and deliver `final/` artifacts.

## Quantitative Look Values (Measured Production Targets)
- **Day preset (`lights.ts`):** `az 75 / el 48`, `lit [1.58, 1.5, 1.33]`, `shade [0.3, 0.29, 0.36]`, `lift [0.05, 0.06, 0.11]`, sky `#3e7fd2 -> #b8d0ec`, `fog #b8d0ec` `25->300 m`, `uSat 1.08`, median luma `~0.57`.
- **Golden preset (`lights.ts`):** `az 6 / el 7`, `lit [1.5, 0.68, 0.24]`, `shade [0.15, 0.15, 0.3]`, `lift [0.04, 0.06, 0.17]`, sky `#ffc47c -> #8a6f8a`, `fog #efb489` `50->380 m`, sun disc `#ffcf9e` + additive bloom, real card cast shadows (`actorShadow: true`), inner golden rim on skin/torso only.
- **Ink (`ink.ts`):** `#030303`, `widthNear 5.1 -> widthFar 3.3 px` (`6->90 m` at 1080x1920), `creaseScale 0.8`, `angleLo 35 / angleHi 50`, `depthLo 0.01 / depthHi 0.03`, `farOpacity 0.95`, `fogInk 0.3`.
- **Lens & Bloom (`lensblur.ts`, `Bridge.tsx`):** `cInf` at 1080: `15-16` (CU/river), `12-14` (MS/inserts), `5-7` (park/sway), `0` (wides/aerials/tourists). Bloom: `ADD`, `threshold 1.0`, `intensity 0.5`, `levels 6`, `radius 0.6`.
- **Characters (`toon.ts`):** bean head `H/W 0.94` (`nTop 1.75`, `nBot 2.3`, `egg -0.12`), plum ink `#241726`, eyes `0.26 W` apart, no blush or eye catchlights, adults `3.5` head-heights, stick limbs `~0.055 W`, walk bob `3-7%`, lean `1-7 deg`, blinks `0.5-2.3 s` (4 frames).

## Readability Traps to Avoid
1. **Swings:** Always draw two ropes to a wide plank with the child between them (`swingKid`); one rope behind a character reads as a hanging.
2. **Near-lens props:** Keep props > 2 m from moving cameras (`FOREGROUND` / `flotsam`) or they clip as giant blobs.
3. **Foreground bushes:** Must be recognisably shaped (`kitClone`), never clipped into ambiguous green balls.
4. **Flags:** Never use red + yellow star/diamond unless intentional; use period-accurate flags.
5. **Painted signs:** Use unlit `MeshBasicMaterial` on the sign face so side lighting doesn't turn text/pictograms unreadable grey-blue.
6. **Golden rim light:** Inner rim on head skin/torso only — never an offset outer silhouette copy.
7. **Railings:** Keep camera ~2.5 m high on side shots so rails cross legs, not character chests/faces.
8. **Static holds:** Never leave a hold static >= 4 frames; `short_qa.py` flags frozen spans >= 12 frames.

