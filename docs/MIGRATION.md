# Migration Notes: `claude-animated-shorts` -> Antigravity `cartoon-3d-short`

This document records every modification made by **Akash Pattanayak** while migrating `mromidev/claude-animated-shorts` (MIT, Copyright (c) 2026 Mr omi) into an Antigravity-native Agent Skill.

---

## 1. Preserved Unchanged (Core Engine & Quantitative Style)
- **Visual Engine (`.agents/skills/cartoon-3d-short/templates/bridge/`):** All 13 TypeScript/TSX modules (`build.ts`, `cardshade.ts`, `cast.ts`, `grade.ts`, `ink.ts`, `lensblur.ts`, `lights.ts`, `paint.ts`, `shade.ts`, `story.ts`, `toon.ts`, `world.ts`) retain the exact 2D-in-3D rendering quality, GLSL shaders, post-processing pass order (`ink -> lens pre -> lens main -> bloom -> NEUTRAL tone map -> grade`), Canvas2D `Pen` API, and measured look parameters. (`Bridge.tsx` uses a typed `passes: React.ReactElement[]` array instead of inline `null` ternaries inside `<EffectComposer>` so it compiles under React 19 strict TypeScript types with `@react-three/postprocessing@3.0.4`.)
- **Audio Engine (`.agents/skills/cartoon-3d-short/templates/audio/`):** All 7 Python synthesis/mixing modules (`dsp.py`, `instruments.py`, `sfx_gen.py`, `sfx.py`, `music.py`, `timeline.py`, `mix.py`) and `cues.md` are preserved verbatim.
- **Style Documentation (`.agents/skills/cartoon-3d-short/references/`):** `STYLE_BIBLE.md` and all 8 markdown reports in `references/reports/` are preserved.

## 2. Claude-Specific Removals & Antigravity Replacements

| Upstream Claude Mechanism | Antigravity Replacement |
|---|---|
| `~/.claude/skills/cartoon-3d-short/` | `.agents/skills/cartoon-3d-short/` (workspace) or `~/.gemini/config/skills/cartoon-3d-short/` (global) via `install.py` |
| Mandatory `"Opus max verifies every check"` | Antigravity's native image inspection (`read_file` on stills/contact sheets) + optional `invoke_subagent` review or sequential self-audit |
| `SendMessage` agent resume loop | File-based reports (`out/qa/REPORT.md`) + optional `invoke_subagent`/`send_message` when subagents are enabled |
| `SendUserFile` & Claude memory updates | Standard deliverables saved in `projects/<name>/final/` + `production-notes.md` |
| Monolithic `SKILL.md` | Progressive-disclosure `SKILL.md` linking to `docs/WORKFLOW_*.md` and on-demand `references/reports/*.md` |

## 3. Portability, Hardware & Cost Improvements
1. **Cross-Platform Rendering (`render_stills.mjs`, `render_video.mjs`):**
   - Replaced hardcoded `C:/Program Files/Google/Chrome/Application/chrome.exe` and `D:` drive comments with cross-platform Chrome/Chromium detection (`CHROME_PATH`, Windows/macOS/Linux default paths, or Remotion bundled shell).
   - Added `draft`, `balanced`, and `final` rendering profiles plus resumable frame-chunk rendering (`--frames a-b`).
   - Added pre-render disk space checks for `REMOTION_TMP` and duration-verified FFmpeg muxing (`ffprobe` check before `-map 0:v:0 -map 1:a:0`).
2. **Disk Temp Management (`temp_manager.py`):**
   - Safely lists stale `remotion-webpack-bundle-*` and `puppeteer_dev_chrome_profile-*` folders and refuses deletion without explicit `--clean --yes` confirmation (skipping recently modified active bundles).
3. **Generic Project & Sandbox Utilities (`init_project.py`, `extract_shots.py`, `merge_sandboxes.py`):**
   - `init_project.py` scaffolds independent `projects/<name>/` directories so templates are never overwritten.
   - `extract_shots.py` replaces bridge-hardcoded `bridge_shots.py` to parse arbitrary `story.ts` timelines.
   - `merge_sandboxes.py` replaces Unix/hardcoded-path `bridge_merge.py` with cross-platform Python `pathlib` + `--resync`.
4. **Enhanced QA (`qa_short.py`) & Word Alignment (`align_words.py`):**
   - `qa_short.py` retains all frame/loudness checks from `short_qa.py` while adding explicit pass/fail checks and generating structured `REPORT.md`.
   - `align_words.py` adds offline Whisper JSON conversion, transcript-to-timing bootstrap, and timestamp validation.
5. **Private Reference Material Exclusion:**
   - Upstream `references/frames/` (38 JPEGs) and `references/sheets/` (20 JPEGs) are excluded from `.agents/skills/cartoon-3d-short/` and `.gitignore`d so private third-party study frames are never accidentally uploaded or redistributed.

