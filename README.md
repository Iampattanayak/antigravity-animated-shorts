# Antigravity Animated Shorts (`cartoon-3d-short`)

**Created & ported to Google Antigravity by Akash Pattanayak**, adapted from [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) (MIT License, Copyright (c) 2026 Mr omi).

Generate original **55–70 second vertical (9:16, 1080x1920 -> 2K 1440x2560)** animated story shorts locally on your own computer—combining **2D illustrated Canvas2D cartoon characters** inside **procedural 3D Three.js worlds** rendered through **Remotion**, with custom **GLSL ink outlines**, **thin-lens depth of field**, **two-tone lighting**, **gliding cinematic cameras**, **synthesized Python music & SFX**, and **automated frame-by-frame QA**.

No Claude Code, no Blender, and no paid AI video-generation APIs required.

---

## Features Preserved & Enhanced
- **Hybrid 2D-in-3D Engine (`templates/bridge/`):** All 13 core TypeScript/GLSL modules preserved intact (`ink -> lens pre -> lens main -> bloom -> NEUTRAL tone map -> grade`).
- **Procedural Audio Engine (`templates/audio/`):** NumPy/SciPy DSP, additive/modal instruments, stick-slip & formant SFX, ducked section score (`+3 dB` music / `-6 dB` SFX / gain-only voice), `-15 LUFS` mastering.
- **Antigravity-Native Progressive Disclosure:** Lightweight `SKILL.md` loads detailed workflow guides and quantitative reports only when needed.
- **Hardware & Disk Profiles:** `draft` (540x960), `balanced` (1080x1920), and `final` (1440x2560 CRF 16) profiles, plus `REMOTION_TMP` disk monitoring (`temp_manager.py`).
- **Cross-Platform Tooling:** Portable Windows 10/11, Linux, and macOS scripts (`init_project.py`, `render_stills.mjs`, `render_video.mjs`, `extract_shots.py`, `qa_short.py`, `install.py`).

## Quick Start

1. **Check prerequisites** (Node.js, npm, Python 3 with `numpy`/`scipy`/`Pillow`, FFmpeg/FFprobe, Chrome/Chromium):
   ```bash
   python .agents/skills/cartoon-3d-short/scripts/check_env.py
   ```
2. **Install the skill** (into your workspace or globally for all workspaces):
   ```bash
   # Workspace install
   python install.py --workspace .

   # OR Global install (~/.gemini/config/skills/cartoon-3d-short/)
   python install.py --global
   ```
3. **Open Antigravity** and prompt:
   > *"Create a cinematic animated short explaining why the Broughton suspension bridge collapsed when soldiers marched across it."*

## Documentation
- [Source Audit](./docs/SOURCE_ANALYSIS.md) — Complete dependency map and audit of the upstream repository.
- [Architecture](./docs/ARCHITECTURE.md) — Visual, audio, and Antigravity skill architecture.
- [Installation Guide](./docs/INSTALLATION.md) — Windows, Linux, and macOS setup and dependency matrix.
- [Migration Notes](./docs/MIGRATION.md) — Exact differences between `claude-animated-shorts` and this Antigravity port.
- [Performance & Low-Spec Guide](./docs/PERFORMANCE.md) — Draft/Balanced/Final profiles, VRAM/RAM tuning, and `REMOTION_TMP`.
- [Quality Assurance](./docs/QUALITY_ASSURANCE.md) — Automated frame/audio checks and visual audit workflow.
- [Troubleshooting](./docs/TROUBLESHOOTING.md) — Common errors, disk issues, and readability fixes.

## Attribution & License
- **Antigravity Skill & Tooling:** Created by **Akash Pattanayak** (Antigravity Agent Skills format, cross-platform Python/Node scripts, hardware profiles, `REMOTION_TMP` safeguards, verification suite, and documentation).
- **Original Project & License:** MIT License, Copyright (c) 2026 Mr omi ([LICENSE](./LICENSE)).
- **Reference Study Material Notice:** Private reference frames and contact sheets from the upstream study are **excluded from redistribution** (`.gitignore`d). Only quantitative style reports (`STYLE_BIBLE.md` and `references/reports/*.md`) are bundled for local style calibration. Every generated short must use original scripts, characters, staging, and audio.

