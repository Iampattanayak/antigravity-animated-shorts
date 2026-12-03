# Installation Guide

## Prerequisites

| Dependency | Recommended / Tested Baseline | Purpose |
|---|---|---|
| **Node.js** | v20+ (verified on v24.15.0) | Remotion bundler/renderer & TypeScript toolchain |
| **npm** | v10+ (verified on v12.0.2) | Installing Remotion, Three.js, React packages per project |
| **Python 3** | 3.10+ | Audio synthesis, QA checks, project scaffolding, installer |
| **Python Packages** | `numpy` (~2.x), `scipy` (~1.1x), `Pillow` (~11-12.x) | Audio DSP/mixing (`numpy`, `scipy`) & contact sheets (`Pillow`) |
| **FFmpeg & FFprobe** | 6.x / 7.x | Final H.264 + AAC muxing, `ebur128` loudness, frame extraction |
| **Chrome / Chromium** | System Google Chrome or Remotion Headless Shell | WebGL/ANGLE rendering of Three.js scenes |

> **Note on Dependency Versions:** Remotion projects created by `init_project.py` pin the exact compatible stack from the upstream baseline:
> `remotion@4.0.290`, `@remotion/cli@4.0.290`, `@remotion/three@4.0.290`, `@remotion/bundler@4.0.290`, `@remotion/renderer@4.0.290`, `three@0.175.0`, `@react-three/fiber@9.1.2`, `@react-three/postprocessing@3.0.4`, `postprocessing@6.37.2`, `react@^19.0.0`.

---

## Step 1: Install System Tools

### Windows 10 / 11
1. Install **Node.js LTS** (includes `npm`).
2. Install **Python 3** from python.org or `winget install Python.Python.3.12` (ensure "Add python.exe to PATH" is enabled and disable the Windows Store `python.exe` execution alias if it shadows Python).
3. Install **FFmpeg** (`winget install Gyan.FFmpeg`) and verify `ffmpeg -version` and `ffprobe -version`.
4. Install Python libraries:
   ```powershell
   python -m pip install numpy scipy pillow
   ```

### macOS
```bash
brew install node python ffmpeg
python3 -m pip install numpy scipy pillow
```

### Linux (Ubuntu / Debian)
```bash
sudo apt-get update && sudo apt-get install -y nodejs npm python3 python3-pip ffmpeg
python3 -m pip install numpy scipy pillow
```

---

## Step 2: Install the Antigravity Skill

Clone or download this repository, then run `install.py` (no administrator privileges required):

### Option A: Workspace Installation
Installs to `<your-workspace>/.agents/skills/cartoon-3d-short/`:
```bash
python install.py --workspace /path/to/your/workspace
```

### Option B: Global Installation
Installs to `~/.gemini/config/skills/cartoon-3d-short/` (available across all Antigravity workspaces):
```bash
python install.py --global
```

Add `--force` to intentionally overwrite an existing installation. Use `--dry-run` to validate and preview the target path without writing files.

---

## Step 3: Verify Environment & Reload Antigravity

Run the environment checker:
```bash
python .agents/skills/cartoon-3d-short/scripts/check_env.py
```

Configure `REMOTION_TMP` on a drive with at least **5–10 GB free space** (Remotion bundles copy `public/` into temp storage):
- **Windows PowerShell:** `$env:REMOTION_TMP = "D:\remotion-tmp"`
- **macOS / Linux:** `export REMOTION_TMP="$HOME/remotion-tmp"`

Finally, reload or reopen your workspace in **Antigravity IDE / Antigravity App** and start a new conversation. Antigravity automatically discovers `.agents/skills/cartoon-3d-short/SKILL.md` or `~/.gemini/config/skills/cartoon-3d-short/SKILL.md`.

