# Stage 7 Workflow: Look-Checks, Hardware Profiles, Rendering & QA

Load this guide when rendering stills, running visual/technical QA, managing `REMOTION_TMP`, or exporting `final.mp4`.

---

## 1. Three Hardware-Aware Rendering Profiles

Never silently degrade the final export. Use profiles explicitly per stage:

| Profile | Use Case | Resolution & Scale | Stills / Frames | Notes |
|---|---|---|---|---|
| `draft` | Rapid layout, camera & character checks | `540x960` (`--scale 0.5`, `--dpr 0.5`) | Representative keyframes | Fast iteration (~3-8 s/still after bundle), low VRAM/RAM |
| `balanced` | Mid-production look & motion checks | `1080x1920` (`--scale 1.0`) | Shot previews or chunks (`--frames a-b`) | Full 1080p post-processing check at moderate memory |
| `final` | Delivery master | `1440x2560` (`--scale 1.3333`) | All frames (`0` to `TOTAL - 1`) | H.264 `--crf 16`, full post chain, full `qa_short.py` |

### Low-Spec Hardware Tips (4–6 GB VRAM, 8–16 GB RAM, iGPU)
- Bundle once per code edit and render multiple stills in a single `render_stills.mjs` invocation.
- Render long `final` videos in resumable shot chunks (`--frames a-b`) if memory climbs, or set `--concurrency 1` / `2`.
- Keep `grain: false` (default) — film grain quadruples H.264 output size and degrades YouTube compression.
- Keep `Bridge.tsx` `EffectComposer` order unchanged: `ink -> lens pre -> lens main -> bloom -> NEUTRAL tone map -> grade` (`MSAA 4`).

## 2. `REMOTION_TMP` & Disk Space Safety
Every Remotion bundle copies `public/` (~1.3 GB if Kenney assets are present) into temp storage (`remotion-webpack-bundle-*`).
1. Always set `REMOTION_TMP` to a drive/folder with ample free space (e.g., `D:/remotion-tmp` or `<workspace>/remotion-tmp`).
2. Before bundling or rendering, `render_stills.mjs` / `render_video.mjs` / `temp_manager.py` checks free disk space and warns if `< 4 GB` is free.
3. Inspect stale temp folders safely with `python scripts/temp_manager.py --status`.
4. **Never delete temp folders automatically while a render may be active, and ask user confirmation before deleting user/temp data** (`python scripts/temp_manager.py --clean` prompts or requires explicit approval).

## 3. Look-Check & Visual Review Loop
1. Render representative stills across every shot:
   ```bash
   node scripts/render_stills.mjs --entry src/index.ts --comp <CompName> --out out/previews/x_ --frames 10,150,450,900 --profile draft
   ```
2. Optionally create side-by-side contact sheets against previous iterations or approved frames:
   ```bash
   python scripts/sbs_sheet.py out/previews/sheet.jpg --ours out/previews/x_10.jpg out/previews/x_150.jpg
   ```
3. Inspect rendered JPEGs directly with Antigravity's image-reading (`read_file` on `.jpg`/`.png`) or delegate independent review to a subagent if available (`invoke_subagent`).
4. Score & check all 10 criteria:
   - Camera composition & foreground framing
   - Character proportions & facial readability
   - Environment detail & scale
   - Colour & day/golden lighting
   - World black ink & character plum ink
   - Depth of field (`cInf`, eye focus)
   - Motion continuity (no static holds >= 4 f)
   - Contact & cast shadows
   - Painted texture quality
   - Readability traps (swing ropes, near-lens props, unlit signs, flags, rail height)
5. When working with isolated module sandboxes (`cam`, `world`, `mat`, `char`, `post`), never edit the same file from two agents concurrently. Merge via `python scripts/merge_sandboxes.py --project <dir> --owners cam,world,mat,char,post --resync` and verify with `npx tsc --noEmit`.

## 4. Final Render & FFmpeg Muxing
1. Render video-only H.264 stream (or use `render_video.mjs`):
   ```bash
   npx remotion render src/index.ts <CompName> out/renders/video.mp4 --codec h264 --crf 16 --scale 1.3333
   ```
2. Verify video and `audio/mix.wav` durations with `ffprobe` (do not rely blindly on `-shortest`):
   ```bash
   ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 out/renders/video.mp4
   ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 audio/mix.wav
   ```
3. Mux explicitly mapping video from `0` and audio from `1` (Remotion's own audio track is silent):
   ```bash
   ffmpeg -y -i out/renders/video.mp4 -i audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -shortest final/final.mp4
   ```

## 5. Automated & Visual QA (`out/qa/REPORT.md`)
1. Extract shot boundaries: `python scripts/extract_shots.py src/short/story.ts out/qa/shots.json`
2. Run automated frame-by-frame & audio QA:
   ```bash
   python scripts/qa_short.py final/final.mp4 out/qa out/qa/shots.json
   ```
3. Inspect `out/qa/REPORT.md` and the generated 2 s contact sheets (`out/qa/sheet_*.jpg`) using `read_file`. Confirm:
   - Expected frame count, resolution (`1440x2560`), FPS (`30`), duration
   - `48000 Hz` stereo audio, `ebur128` ~`-15 LUFS`, no clipping, no unintended silences
   - `0` black frames, `0` unplanned white frames, `0` frozen spans >= 12 f, `0` unplanned pop spikes
4. Document any fixes applied and remaining limitations in `out/qa/REPORT.md` and `final/production-notes.md`.

