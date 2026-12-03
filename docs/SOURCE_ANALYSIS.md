# Source Repository Audit: `mromidev/claude-animated-shorts`

**Audited Source:** `https://github.com/mromidev/claude-animated-shorts` (MIT License, Copyright (c) 2026 Mr omi)  
**Audit Scope:** Complete inspection of all 98 repository files (`SKILL.md`, `README.md`, `LICENSE`, `templates/bridge/*`, `templates/audio/*`, `templates/scripts/*`, `templates/SCRIPT_example.md`, `templates/sandbox_index_example.tsx`, `references/STYLE_BIBLE.md`, `references/reports/*`, `references/frames/*`, `references/sheets/*`).

---

## 1. Original System Architecture

The upstream project implements a **hybrid 2D-cartoon-characters-in-a-3D-world** vertical video pipeline (1080x1920 base at 30 fps, exported at 1440x2560 via `--scale 1.3333`) using **Three.js inside Remotion**, procedural **Canvas2D** art/textures, custom **GLSL post-processing**, **NumPy/SciPy** procedural audio synthesis, and **FFmpeg** muxing/QA. No AI video generation APIs or Blender pipelines are used.

### Technology Stack (Observed in `references/reports/CONTEXT.md` & Source Imports)
- **Video & Composition:** Remotion (`remotion` ~4.0.290, `@remotion/three`, `@remotion/bundler`, `@remotion/renderer`)
- **3D Rendering:** Three.js (`three` ~0.175.0), React Three Fiber (`@react-three/fiber` ~9.1.2)
- **Post-Processing:** `postprocessing` (~6.37.2), `@react-three/postprocessing` (~3.0.4)
- **2D Illustration & Procedural Textures:** HTML5 Canvas2D (`Pen` drawing API + procedural painters)
- **3D Props:** `GLTFLoader` (`three/examples/jsm/loaders/GLTFLoader.js`) loading CC0 Kenney Nature Kit `.glb` assets from `public/bridge/kenney/*.glb` (recolored & converted to `twoTone(MeshLambertMaterial)`)
- **Audio Synthesis & Mastering:** Python 3 with `numpy` (~2.4) and `scipy` (~1.18) (standard library `wave`, `math`, `json`, `subprocess`, `os`)
- **Visual QA & Sheets:** Python 3 with `numpy`, `Pillow` (`PIL` ~12), `ffmpeg`, `ffprobe`

---

## 2. Complete Component & Dependency Map

### A. Visual & 3D Rendering Engine (`templates/bridge/`)

```text
Bridge.tsx (Remotion Composition + R3F ThreeCanvas + EffectComposer)
 ├── story.ts        [Timeline, SHOTS, XFADE, FLASH_AT, CAMS, KICKS, DOF/dofAt, FOREGROUND, physics]
 ├── lights.ts       [LIGHTS (day/golden presets), LOOK (sky stops, water, clouds, bounce, sat)]
 ├── shade.ts        [twoTone() custom shader injection, LFB shadow capture, TONE/CHAR uniforms, untone()]
 ├── ink.ts          [InkPass (world-only normal+depth Sobel/2nd-diff edge mask), NOINK layer, noInkFallback()]
 ├── lensblur.ts     [LensBlur (16-tap pre + 64-tap Vogel disc main + 32-tap near-field DOF), GrainEffect]
 ├── grade.ts        [GradeEffect (7-knot Hermite RGB curve, 3-zone sat/tint, vignette), GRADES, gradeFor()]
 ├── paint.ts        [ctex() cache, rng(), jit(), planksHD, beamHD, stoneHD, cobbleHD, roofHD, grassHD, facadeHD, waterMarks, cloudHD, chainHD]
 ├── build.ts        [Batch geometry merger, Strand tube/interlocking-link builder, addVeg(), bannerProp(), prop(), kitClone(), house(), buildTown()]
 ├── toon.ts         [Pen Canvas2D API, blobPts/headBlob, 14-expr face library, bodyFront/bodySide/swingKid, fx* sprite drawers]
 ├── cardshade.ts    [cardShade() lit-card shader (tint, bright shadow floor, directional gradient, golden inner rim), blobMaterial()]
 └── world.ts        [World class: loadKit(), sky shader, camera-relative frozen-per-shot sun, fog, water shader, bridge deformation, cast/fx pooling]
```

#### Module Responsibilities & Contracts
1. **Camera & Animation (`story.ts`):**
   - `SHOTS`: `{ id, a, b, light, crowd, tau, towns? }`.
   - `XFADE`: crossfade durations (6-8 frames) handled in `Bridge.tsx` by stacking two `<ShotView>` layers via `layersAt(f)`.
   - `FLASH_AT`: 4-frame white flash opacity decay `[1, 0.75, 0.45, 0.2]`.
   - `CAMS`: per-shot keyframe arrays `{ f, dur?, cut?, s: f => Shot }` with symmetric `glide` (`smootherstep`, 18-40 frames) or `cut: true`, `pushK()` continuous push-ins (`dolly()` / `zoom()`), `rolled()` tilts (4-5 deg).
   - `KICKS` / `kickAt()`: 7-frame alternating-sign impact shakes decaying as `(1 - n/7)^1.5`.
   - `DOF` / `dofAt()` / `focusAt()`: per-beat circle-of-confusion radius `cInf` at 1080x1920 and focus world point.
   - `FOREGROUND`: frame-bounded near framing props hidden outside their shot so crossfade layers never double-render them.
2. **Lighting & World Shading (`lights.ts`, `shade.ts`, `world.ts`):**
   - `LIGHTS` (`day` / `golden`) and `LOOK` define camera-relative sun (`az`, `el`), `lit`/`shade`/`lift` multipliers, character card parameters, fog range/color, sky 5-stop elevation curve, and water palette.
   - `shade.ts`: `twoTone()` patches `MeshLambertMaterial` / `MeshPhongMaterial` via `onBeforeCompile` using `LFB` (`ShaderChunk.lights_fragment_begin` modified to expose `sunVis`) to render crisp two-tone sun/shade with cool violet-blue shadow lift and zero indirect hemisphere wash.
   - `untone()` iteratively inverts Three.js `PBRNeutral` tone mapping (60 iterations) so sky, fog, and water hit exact measured sRGB targets after tone mapping.
   - `world.ts` freezes sun direction per shot (`shotSun`), updates `TONE` and `CHAR` uniforms per frame, culls scenery blocking camera sight-lines (`sightLines()` -> `inTheWay()`), poses dynamic geometry (`poseBridge`), and pools actors/effects.
3. **Environment & Textures (`build.ts`, `paint.ts`):**
   - `paint.ts`: deterministic PRNG (`rng`) + cached Canvas2D procedural textures (`ctex`) at 72-1024 texels/m (`planksHD`, `beamHD`, `stoneHD`, `cobbleHD`, `roofHD`, `grassHD`, `facadeHD`, `waterNear`/`waterFar`, `cloudHD`, `chainHD`).
   - `build.ts`: `Batch` merges static meshes by material; `Strand` builds box tubes or 440-link interlocking chains (`CHAIN_MATS`); `addVeg()` replaces faceted Kenney trees/bushes/hedges with smooth-normal clustered spheres (`lobeGeo`, `hedgeGeo`) so world ink draws clean silhouettes; `house()` adds 3D plinths, cornices, window sills/hoods, door steps, and chimneys matching `facadeHD`.
4. **Characters & Lit Cards (`toon.ts`, `cast.ts`, `cardshade.ts`):**
   - `toon.ts`: `Pen` Canvas2D wrapper on a `600x1000` design canvas (`soles` at `y = 975`), `blobPts()`/`headBlob()` superellipse bean heads (`H/W = 0.94`, `nTop = 1.75`, `nBot = 2.3`, `egg = -0.12`), thick-thin plum ink (`#241726`, `inkRing()`), `shadedFill()`/`gradFill()`, 14 expressions (`FACE`), 4-frame blinks, `bodyFront()`, `bodySide()` (2-bone IK + cycloid swing foot), `swingKid()`, and 2D effect drawers (`fxNote`, `fxBurst`, `fxSplash`, `fxPuff`, `fxStars`, `fxCreak`, `fxRing`, `fxSign`, `fxShadow`, `fxContact`, `fxPlank`, `fxDrum`, `fxBlob`).
   - `cast.ts`: `Pool` reuses offscreen canvases keyed by drawing options + quantized parameters (`tier(d)` selects `1800x3000`, `1080x1800`, `480x800`, or `240x400` by camera distance); `Actor` yaw-billboards (`NOINK` layer); `Fx` unlit/soft/multiply-blob cards.
   - `cardshade.ts`: `cardShade()` removes emissive maps and shades cards with `CHAR` uniforms (`uCharTint`, `uCharShade`, directional side gradient, and golden-hour inner skin/torso rim light).
5. **Post-Processing Pipeline (`Bridge.tsx`, `ink.ts`, `lensblur.ts`, `grade.ts`):**
   - Strict EffectComposer order (`multisampling={4}`):
     1. `InkPass` (`ink.ts`): separate `Pass` before blur (`needsSwap = false`, `needsDepthTexture = true`). Renders layer-0 world normals+depth (excluding `NOINK`), computes 2nd-difference `1/z` silhouette lines (`5.1 -> 3.3 px` at `6 -> 90 m`) and normal-crease lines (`35-50 deg`), suppresses ink behind nearer `NOINK` cards via `tMainDepth`, scales widths by `pxScale = height / 1920`, and composites `#030303` fog-tinted ink in display gamma.
     2. `LensBlur.pre` (`lensblur.ts`): 16-tap gather (`spread = 0.287`) filling disc gaps.
     3. `LensBlur.main` (`lensblur.ts`): 64-tap Vogel disc (`spread = 0.958`) + 32-tap near-field foreground gather, depth-occlusion-safe, resolution-scaled (`resolution.y / 1920`).
     4. `BloomEffect`: `BlendFunction.ADD`, `intensity = 0.5`, `luminanceThreshold = 1.0`, `mipmapBlur`, `levels = 6`, `radius = 0.6`, mip size anchored to 1920 height so glow stays resolution-independent.
     5. `ToneMappingEffect`: `ToneMappingMode.NEUTRAL`.
     6. `GradeEffect` (`grade.ts`): display-referred sRGB 7-knot monotone cubic Hermite curve + 3-zone saturation + BT.709 zero-luma 3-way split-tone tint + elliptical vignette (`GRADES.day` / `GRADES.golden`).
     7. `GrainEffect` (`lensblur.ts`): present in code, **OFF by default** (`grain: false`) to match reference and avoid 4x video file bloat.

### B. Audio Synthesis & Mastering Engine (`templates/audio/`)

```text
mix.py (Master pipeline: -15 LUFS integrated, <= -1.2 dBTP, 48 kHz 24-bit stereo)
 ├── timeline.py     [Mirrors story.ts timing constants, column_distance(), dist_fx(), footfalls(), tourist_steps()]
 ├── dsp.py          [Filters, biquads, colored/smooth noise, STFT shape(), modal(), pan/widen, make_ir/convolve_st, BS.1770-4 meter, WAV I/O]
 ├── instruments.py  [Additive/modal brass, glock, vibes, musicbox, triangle, fife, human whistle, snare, cymbal, timpani, brush, pluck, pad]
 ├── music.py        [Original Bb major 120 bpm march + section arrangements + hall/yard IRs + per-track LUFS balance]
 ├── sfx_gen.py      [Stick-slip creak engine, clink, rattle, boots, column_stomp, deck_flex, chain_groan, bolt_snap, splash_big, water_bed, formant vox]
 └── sfx.py          [Event-driven cue list timed to timeline.py, -6 dB event rule, distance LPF + valley IR reverb]
```

**Verified Mixing Convention (`mix.py` & `sfx.py`):**
- Voice (`voice/voice.wav`, 48 kHz): gain-only (`+G` dB at master), no EQ/compression/pitch.
- Music (`music.py` -> `mix.py`): ducked `-3.0 dB` under speech spans from `words.json`, then automated per section to `MUSIC_TARGET` (`-9.5` to `-12.0 LU` relative to voice — this implements the user's `"+3 dB music"` standard compared to the earlier `-13 LU` baseline), plus `DIPS` under quiet sentence endings.
- SFX (`sfx.py`): each `"event"` cue starts from a `naive` loudness (LU relative to voice stem, measured by max momentary loudness) and applies `SFX_DB = -6.0` (`applied = naive - 6.0 + extra`), plus distance attenuation/LPF/reverb; `"bed"` cues use integrated loudness without the `-6 dB` offset.
- Master: `v + m + s_st` scaled iteratively to `-15.0 LUFS`, passed through a 4x-oversampled look-ahead limiter (`-1.2 dBTP`), written as `mix.wav`, `stem_voice.wav`, `stem_music.wav`, `stem_sfx.wav`, and `cues.md`, with `_cache/*.npy` stem caching.

### C. Rendering, Sandbox Merge & QA Utilities (`templates/scripts/`)

| Script | Inputs | Outputs | Role |
|---|---|---|---|
| `bridge-stills.mjs` | `<outPrefix> <frames> [scale]`, `BRIDGE_ENTRY`, `REMOTION_TMP` | `<outPrefix><frame>.jpg` | Bundles Remotion entry once, renders ANGLE GPU stills |
| `bridge_shots.py` | `story.ts` path | `out/bridge/shots.json` | Regex-parses `SHOTS`, `XFADE`, `FLASH_AT`, `cuts`, `KICKS` for QA |
| `bridge_merge.py` | `[cam,world,mat,char,post]` | Updates main + `backup/` | Merges sandbox-owned files safely into main |
| `sbs_sheet.py` | `--ours ... --ref ... [--h 640]` | Side-by-side `.jpg` | Creates comparison contact sheets |
| `short_qa.py` | `<video.mp4> <outdir> [shots.json]` | `report.md`, `perframe.npz`, `sheet_NNNN.jpg` | Checks resolution, fps, duration, ebur128 loudness, silence, black/white/frozen/pop frames, per-shot luma/sat |

### D. Reference Study Materials (`references/`)
- `references/STYLE_BIBLE.md`: Narrative & visual measurements from 20 reference shorts (3.7 wps, 55-70 s, hook/setting/escalation/mystery/pivot/callback).
- `references/reports/`: `CONTEXT.md` + 7 quantitative reports (`characters.md`, `depth.md`, `grade.md`, `lighting.md`, `motion.md`, `outlines.md`, `textures.md`).
- `references/frames/` (38 JPEGs) and `references/sheets/` (20 JPEGs): **Private local study references only** — must never be uploaded, published, or sent externally.

---

## 3. Execution Sequence

1. **Topic Research & Verification** -> `SCRIPT.md` (verified facts + sources, 8-beat original script at ~3.7 wps, 55-70 s, no captions by default).
2. **Voice & Word Alignment** -> `voice/voice.wav` (48 kHz) + `voice/words.json` (hand-verified word timestamps).
3. **Shot Plan** -> `story.ts` (copy `templates/bridge/` to project `src/`, set `SHOTS`, `XFADE`, `FLASH_AT`, `CAMS`, `KICKS`, `DOF`, `FOREGROUND` with reactions landing 0-3 frames before words).
4. **World, Cast & Post Implementation** -> Modular updates to `lights.ts`, `world.ts`, `build.ts`, `paint.ts`, `toon.ts`, `cast.ts`, `cardshade.ts`, `ink.ts`, `lensblur.ts`, `grade.ts`.
5. **Low-Res Stills & Look Checks** -> Render key stills via stills script + `sbs_sheet.py`, inspect visually, iterate by ownership module.
6. **Lock Timeline & Audio Synthesis** -> Lock `story.ts` timing constants, mirror into `timeline.py`, run `mix.py` -> `mix.wav`, stems, `cues.md`.
7. **Final Remotion Render & FFmpeg Mux** -> `npx remotion render ... --codec h264 --crf 16 --scale 1.3333`, verify stream durations, mux with `-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k`.
8. **Automated & Visual QA** -> Run shot extractor + `short_qa.py`, inspect contact sheets and `report.md`, fix issues, produce `qa/REPORT.md`.

---

## 4. External Dependencies & Compatibility Baseline

- **Node.js / npm:** Tested in upstream with Remotion `4.0.290`, `three 0.175`, `@react-three/fiber 9.1.2`, `@react-three/postprocessing 3.0.4`, `postprocessing 6.37.2`, `@remotion/three`, `@remotion/bundler`, `@remotion/renderer`, `react`, `typescript`.
- **Browser Runtime:** Chromium / Google Chrome with ANGLE/WebGL support for Remotion rendering.
- **Python 3:** `numpy`, `scipy` (for `templates/audio/*`), `Pillow` (for `sbs_sheet.py` & `short_qa.py`).
- **FFmpeg (`ffmpeg` + `ffprobe`):** Required by `mix.py` (`ebur128`), `short_qa.py` (`ffprobe`, `ebur128`, `silencedetect`, rawvideo decode), and final A/V muxing.
- **Optional 3D Props:** CC0 Kenney Nature Kit `.glb` models in `public/bridge/kenney/*.glb` (the loader gracefully skips missing GLBs and `build.ts` already replaces trees/bushes/hedges/banners procedurally).

---

## 5. Migration Audit: Claude-Specific vs. Platform-Independent

### Platform-Independent (Preserve Intact)
- All 13 rendering files in `templates/bridge/` (shaders, Canvas2D `Pen` API, two-tone lighting, post-processing order, camera grammar, procedural painters).
- All 7 Python modules + `cues.md` in `templates/audio/` (DSP, instruments, SFX synthesis, march score, BS.1770-4 loudness mixer).
- Core logic in `templates/scripts/` (`sbs_sheet.py`, `short_qa.py`).
- `references/STYLE_BIBLE.md`, `references/reports/*`, `LICENSE` (MIT, Copyright 2026 Mr omi).

### Claude-Specific / Non-Portable Elements to Migrate
1. **Skill Location & Manifest:** `~/.claude/skills/cartoon-3d-short/SKILL.md` -> Antigravity standard `.agents/skills/cartoon-3d-short/SKILL.md` (workspace) and `~/.gemini/config/skills/cartoon-3d-short/` (global).
2. **Claude-Only Orchestration & Tools in `SKILL.md`:**
   - Remove mandatory `"Opus max verifies every check"`, `SendMessage`, `SendUserFile`, and Claude memory updates.
   - Replace with Antigravity-native workflows: direct filesystem inspection/artifacts, optional `invoke_subagent` (with sequential fallback when subagents are not used), `search_web` for fact verification, and progressive disclosure into `docs/` / `references/`.
3. **Hardcoded Paths & Windows/Unix Assumptions in Scripts:**
   - `bridge-stills.mjs`: hardcodes `"C:/Program Files/Google/Chrome/Application/chrome.exe"`, `id: "BridgeShort"`, `publicDir: "public"`, and comments referencing `D:`. Must support cross-platform Chrome/Chromium auto-detection (or Remotion's bundled browser), configurable composition ID (`COMP_ID`), entry (`SHORT_ENTRY` / `BRIDGE_ENTRY`), `REMOTION_TMP` disk-space check, and render profiles (`draft`, `balanced`, `final`).
   - `bridge_merge.py`: hardcodes `ROOT = os.path.expanduser("your Remotion project")` and `src/videos/bridge`. Must accept CLI arguments (`--project`, `--name`, `--owners`) and resolve paths portably via `pathlib`.
   - `bridge_shots.py`: hardcodes `src/videos/bridge/story.ts`, `out/bridge/shots.json`, and bridge-specific `SNAP|DROP0|DROP1`. Must accept generic `story.ts` and output path, and parse arbitrary numeric constants referenced in `KICKS`.
   - `SKILL.md`: references `~/bridge-short/` and Unix `cp -f`. Must standardize on an isolated per-project directory structure (`projects/<name>/`) and cross-platform Python/Node scripts.
4. **Disk & Resource Management:**
   - Upstream notes ~1.3 GB `public/` copy per Remotion bundle (`remotion-webpack-bundle-*`). Antigravity skill must include cross-platform `REMOTION_TMP` handling, pre-render free-space checks, Draft/Balanced/Final profiles, and safe stale-temp reporting (never auto-deleting active or user files without confirmation).
5. **Reference Material Separation:**
   - Keep `references/frames/` and `references/sheets/` strictly local for study or exclude from redistribution if packaged, with explicit privacy/copyright notices. (In this workspace clone, keep local references intact inside `.agents/skills/cartoon-3d-short/references/` only if appropriate or document clearly — wait: let's check Phase 14!).

