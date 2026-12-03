# Troubleshooting

## 1. `python.exe` Fails With "The file cannot be accessed by the system" (Windows)
- **Cause:** Windows App Execution Alias (`%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe`) is shadowing or substituting for an uninstalled Python.
- **Fix:** Install Python 3.10+ from python.org or `winget install Python.Python.3.12` with "Add Python to PATH" checked, and disable the `python.exe` / `python3.exe` aliases in *Settings -> Apps -> Advanced app settings -> App execution aliases*.

## 2. `ENOSPC` / Disk Filling Up During Remotion Bundles
- **Cause:** Every Remotion bundle copies `public/` (~1.3 GB with 3D kits) into `TEMP/remotion-webpack-bundle-*` and leaves it there.
- **Fix:**
  1. Set `REMOTION_TMP` to a drive with plenty of free space (`$env:REMOTION_TMP = "D:\remotion-tmp"`).
  2. Inspect stale bundles with `python .agents/skills/cartoon-3d-short/scripts/temp_manager.py`.
  3. After confirming no renders are running, run `python .agents/skills/cartoon-3d-short/scripts/temp_manager.py --clean --yes`.

## 3. Remotion Final MP4 Has No Sound
- **Cause:** Remotion writes a silent audio track by default. Running `ffmpeg -i video.mp4 -i mix.wav` without explicit `-map` picks the silent track from `video.mp4`.
- **Fix:** Always map streams explicitly:
  ```bash
  ffmpeg -y -i video.mp4 -i audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -shortest final.mp4
  ```
  (Or use `render_video.mjs --mux audio/mix.wav --final final/final.mp4`, which checks durations first and maps streams correctly.)

## 4. Chrome / WebGL / ANGLE Errors During Render
- **Cause:** Missing Chrome binary or incompatible headless GL flags.
- **Fix:** Set `CHROME_PATH` to your Chrome/Chromium executable (or pass `--browser /path/to/chrome`). `render_stills.mjs` and `render_video.mjs` pass `gl: "angle"` automatically.

## 5. TypeScript Errors Inside `out/`
- **Cause:** Saving scratch `.ts` notes inside `out/` causes `tsc` to pick them up if `tsconfig.json` includes them.
- **Fix:** Keep scratch notes as `.txt` or `.md`, and keep `tsconfig.json` scoped to `src/**/*`.

## 6. Visual Readability Issues Caught in QA
- **White/grey buildings look lavender in shade:** Add warm cream/ochre/sandstone tint to the wall albedo (`STYLES` in `build.ts`) to counter the cool violet-blue shadow multiplier (`shade.ts`).
- **World ink outlines appear around character billboards:** Ensure every `Actor`, `Fx`, sky, cloud, and smoke mesh is on layer `NOINK` and `noInkFallback(world.root)` runs in `Bridge.tsx`.
- **Signs look dark grey-blue and unreadable:** Use unlit `MeshBasicMaterial` on sign faces (`world.ts`).
- **Frozen hold warning (`>= 12 frames`) in `qa_short.py`:** Add `pushK()` dolly or FOV zoom to every camera key in `story.ts` so no hold is static.
- **Audio out of sync after editing `story.ts`:** Re-sync constants in `audio/timeline.py`, clear affected `audio/_cache/*.npy` files, and re-run `python audio/mix.py`.

