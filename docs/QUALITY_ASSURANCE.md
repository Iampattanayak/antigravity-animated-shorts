# Quality Assurance Guide

Every completed short must pass both automated frame/audio verification (`qa_short.py`) and visual inspection against the quantitative style rules in `references/STYLE_BIBLE.md` and `references/reports/`.

---

## 1. Automated Technical QA (`extract_shots.py` + `qa_short.py`)

Run after muxing `final/final.mp4`:
```bash
python .agents/skills/cartoon-3d-short/scripts/extract_shots.py src/short/story.ts out/qa/shots.json
python .agents/skills/cartoon-3d-short/scripts/qa_short.py final/final.mp4 out/qa out/qa/shots.json
```

### Video Checks Performed
- Exact frame count vs `TOTAL` (`story.ts`)
- Vertical resolution (`>= 1080x1920`, target `1440x2560` for 2K final) and FPS (`30`)
- Duration match against `audio/mix.wav`
- **Black frames:** `mean luma < 0.04`
- **Unplanned white frames:** `mean luma > 0.93` outside `FLASH_AT`
- **Frozen sequences:** contiguous spans `>= 12` frames with `frame diff < 0.02`
- **Unplanned visual pops:** frame-diff spikes `> 3x local median + 1.0` outside planned cuts, crossfades, and `KICKS`
- **Per-shot color stats:** median luma mean/std/p2/p98 and saturation per shot
- **Contact sheets:** 2-second (`60` frames, `10x6` grid) `sheet_NNNN.jpg` with burned-in frame numbers for review

### Audio Checks Performed
- Audio stream presence, codec, channels (`2 ch` stereo), and **48,000 Hz** sample rate
- `ffmpeg` `ebur128=peak=true` integrated loudness (target `-15.0 LUFS`), LRA, and true peak (`<= -1.2 dBTP`, no clipping)
- `silencedetect=n=-45dB:d=0.3` to catch unintended audio dropouts

### Output Report
Writes `out/qa/REPORT.md` (passed/failed checks, metrics summary, contact sheet list, and visual audit section) plus raw `out/qa/perframe.npz` and `out/qa/report.md`.

---

## 2. Visual Audit Checklist (Inspect Stills & Contact Sheets)
Inspect `out/previews/*.jpg`, `sbs_sheet.py` comparisons, and `out/qa/sheet_*.jpg` directly:
1. **Camera composition:** Subject eyes/action cleanly framed; `FOREGROUND` props cover 10–25% of an edge without blocking faces.
2. **Character proportions & expressions:** Bean head `H/W ~0.94`, plum `#241726` ink, no blush/catchlights, reactions land `0–3` frames before spoken words, ground contact blobs present (no floating).
3. **Environment & scale:** No intersecting characters/houses, no sight-line obstructions, warm stone/wood albedos (no lavender shaded facades).
4. **Ink & DOF:** World black ink `#030303` crisp on silhouettes & creases; `NOINK` cards never outlined by world ink; DOF blurred cleanly on CU/MS (`cInf 10–16`), sharp on wides.
5. **Readability traps:** Double-roped swing (`swingKid`), no near-lens `< 2 m` prop blobs, unlit readable signs, period-correct flags, camera above railings, creeping push-ins on every hold.

