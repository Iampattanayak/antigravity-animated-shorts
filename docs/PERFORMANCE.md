# Performance & Resource Optimization Guide

This guide covers low-cost AI execution, GPU/VRAM/RAM efficiency, and `REMOTION_TMP` disk management for systems ranging from integrated graphics / 8 GB RAM up to dedicated GPUs.

---

## 1. Three Rendering Profiles

| Profile | Output Resolution | `--scale` | `--dpr` | CRF | Typical Use |
|---|---|---|---|---|---|
| `draft` | `540x960` | `0.5` | `0.5` | `24` | Layout, camera blocking, character placement, quick look-checks |
| `balanced` | `1080x1920` | `1.0` | `1.0` | `20` | Mid-production lighting, ink, DOF, and motion review |
| `final` | `1440x2560` | `1.3333` | `1.0` | `16` | Final delivery master |

Note: R3F clamps `dpr >= 1` by default, so `render_stills.mjs` passes `{ post: { dpr: 0.5 } }` in `draft` profile so the WebGL buffer itself actually renders at half resolution, saving ~4x fillrate and VRAM.

---

## 2. Low-Spec System Recommendations (iGPU, 4–6 GB VRAM, 8–16 GB RAM)
1. **Batch Stills Per Bundle:** Always pass comma-separated frames to `render_stills.mjs` (`--frames 10,150,450,900`) so Webpack/Remotion bundles only once per code change (~40 s bundle, then ~3–8 s per still).
2. **Use Geometry Merging & Canvas Pooling:**
   - Merge static scenery per material with `Batch` (`build.ts`) and use `InstancedMesh` for repeated elements.
   - Keep `Pool` distance tiers in `cast.ts` (`tier(d)`) so distant crowd characters render to `240x400` or `480x800` canvases instead of `1800x3000`.
   - Keep `facadeHD` capped at `2048 px` (`PX = min(72, 2048 / max(wm, hm))` in `paint.ts`).
3. **Chunked / Resumable Final Renders:**
   - Render 2K video in shot chunks (`--frames 0-500`, `--frames 501-1000`, etc.) if browser memory rises on 8 GB RAM machines, or pass `--concurrency 1` or `2`.
4. **Keep Film Grain Off:**
   - `grain: false` is the default (`Bridge.tsx`). Enabling 2.5% grain quadruples H.264 file size (~910 MB vs ~250 MB) and hurts bitrate efficiency.
5. **Progressive Disclosure & Token Economy:**
   - Do not load all 7 `references/reports/*.md` files or full 700-line TypeScript files when only editing camera keys or audio cues. Load only the target module and report.

---

## 3. `REMOTION_TMP` & Disk Space Management
Every Remotion bundle copies `public/` (up to ~1.3 GB when `.glb` kits are present) into temp directories named `remotion-webpack-bundle-*` and `puppeteer_dev_chrome_profile-*`.

- **Configure `REMOTION_TMP`:** Point `REMOTION_TMP` to a drive with plenty of free space before rendering.
- **Monitor Disk Space:**
  ```bash
  python .agents/skills/cartoon-3d-short/scripts/temp_manager.py
  ```
- **Safe Cleanup:** After confirming no render is active and asking the user, clean stale folders older than 2 hours:
  ```bash
  python .agents/skills/cartoon-3d-short/scripts/temp_manager.py --clean --yes
  ```

