# System Architecture

## 1. Repository & Skill Layout

```text
antigravity-animated-shorts/
├── .agents/skills/cartoon-3d-short/
│   ├── SKILL.md                     # Antigravity YAML manifest + concise pipeline & look targets
│   ├── docs/                        # Progressive-disclosure stage guides
│   │   ├── WORKFLOW_STORY.md
│   │   ├── WORKFLOW_WORLD_CAST.md
│   │   ├── WORKFLOW_AUDIO.md
│   │   └── WORKFLOW_RENDER_QA.md
│   ├── templates/
│   │   ├── bridge/                  # Preserved 13-file Three.js + Remotion visual engine
│   │   ├── audio/                   # Preserved 8-file NumPy/SciPy audio & mastering engine
│   │   ├── scripts/                 # Preserved upstream reference scripts
│   │   ├── project_package.json     # Tested Remotion 4.0.290 + Three 0.175 + R3F 9.1.2 deps
│   │   ├── project_tsconfig.json
│   │   ├── project_index.ts
│   │   ├── project_Root.tsx
│   │   ├── SCRIPT_example.md
│   │   └── sandbox_index_example.tsx
│   ├── references/
│   │   ├── STYLE_BIBLE.md           # Script & visual measurements from 20 reference shorts
│   │   └── reports/                 # Quantitative reports (characters, depth, grade, lighting, motion, outlines, textures)
│   ├── scripts/                     # Cross-platform Antigravity execution helpers
│   │   ├── check_env.py
│   │   ├── init_project.py
│   │   ├── temp_manager.py
│   │   ├── align_words.py
│   │   ├── render_stills.mjs
│   │   ├── render_video.mjs
│   │   ├── extract_shots.py
│   │   ├── merge_sandboxes.py
│   │   ├── sbs_sheet.py
│   │   └── qa_short.py
│   └── examples/                    # Reference script, storyboard, and words.json schema
├── docs/                            # User & developer documentation
├── tests/                           # Structural, syntax, typecheck, and audio verification suite
├── install.py                       # Workspace & global skill installer
├── README.md
└── LICENSE
```

## 2. Hybrid 2D-in-3D Visual Pipeline
1. **World Geometry & Shading (`world.ts`, `build.ts`, `paint.ts`, `lights.ts`, `shade.ts`):**
   - Procedural Canvas2D textures (`ctex()`) with deterministic PRNG (`rng()`).
   - Static geometry merged by material (`Batch`), dynamic chains/rails (`Strand`), and sight-line culling (`sightLines()` -> `inTheWay()`).
   - Custom `twoTone()` shader injection on `MeshLambertMaterial` / `MeshPhongMaterial` + `untone()` inverse PBR-Neutral calibration for sky, fog, and water.
2. **2D Cartoon Cast (`toon.ts`, `cast.ts`, `cardshade.ts`):**
   - Distance-tiered offscreen Canvas2D character pool (`Pool`) drawing superellipse bean heads, plum `#241726` variable-width `inkRing()` outlines, 14 facial expressions, and 2-bone IK side-view walk cycles.
   - Yaw-only camera-facing billboards (`Actor`) shaded with `cardShade()` (scene light tint, bright cast-shadow floor, directional side gradient, golden inner rim) and multiply ground contact blobs (`blobMaterial()`).
   - All cards, sky, clouds, and smoke live on layer `NOINK` (`noInkFallback()`).
3. **Post-Processing Chain (`Bridge.tsx`, `ink.ts`, `lensblur.ts`, `grade.ts`):**
   - Exact composer order (`multisampling={4}`):
     `InkPass (layer 0 normals+depth) -> LensBlur.pre (16-tap) -> LensBlur.main (64-tap Vogel + 32-tap near) -> BloomEffect (ADD, thr 1.0) -> ToneMappingEffect (NEUTRAL) -> GradeEffect (7-knot Hermite + 3-zone sat/tint + vignette)`
   - All pixel parameters scale with `output_height / 1920`.

## 3. Isolated Per-Project Workspace (`projects/<name>/`)
Each generated short lives in its own folder, keeping `templates/` untouched:
- `SCRIPT.md`, `PLAN.md`
- `voice/voice.wav`, `voice/words.json`
- `audio/` (`timeline.py`, `sfx_gen.py`, `sfx.py`, `music.py`, `instruments.py`, `dsp.py`, `mix.py`, `mix.wav`, `stems/`, `cues.md`)
- `src/index.ts`, `src/Root.tsx`, `src/short/`
- `assets/`, `public/`, `out/{previews,renders,qa}/`, `final/{final.mp4,project-source/,production-notes.md}`

