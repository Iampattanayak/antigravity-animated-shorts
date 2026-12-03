#!/usr/bin/env python3
"""Frame-by-frame & audio QA for a rendered vertical short: specs, 48 kHz audio check, loudness, silences,
black/white/frozen/pop frame detection, per-shot colour stats, 2 s contact sheets, and REPORT.md."""
import json
import os
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def run(*args):
    return subprocess.run(args, capture_output=True, text=True)


def main():
    if len(sys.argv) < 3:
        print("Usage: python qa_short.py <video.mp4> <outdir> [shots.json]")
        return 1

    vid, out = sys.argv[1], sys.argv[2]
    meta = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else {}
    shots = meta.get("shots", [])
    expected_total = meta.get("total")
    expected_fps = meta.get("fps", 30)

    planned = set()
    for a, b in meta.get("xfade", []) + meta.get("planned", []) + ([meta["flash"]] if "flash" in meta else []):
        planned.update(range(a - 1, b + 1))
    for s in shots:
        planned.update((s["a"] - 1, s["a"]))

    os.makedirs(out, exist_ok=True)
    R = []
    passed, failed = [], []

    pr = json.loads(run(
        "ffprobe", "-v", "error",
        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels:format=duration",
        "-of", "json", vid,
    ).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    au = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    dur_s = float(pr["format"]["duration"])
    R.append(
        f"SPECS {v['width']}x{v['height']} {v['r_frame_rate']} fps, {v.get('nb_frames')} frames, {dur_s:.3f} s; audio: "
        + (", ".join(f"{s['codec_name']} {s['sample_rate']} Hz {s['channels']}ch" for s in au) if au else "NONE")
    )

    if int(v["width"]) >= 1080 and int(v["height"]) >= 1920:
        passed.append(f"Video resolution {v['width']}x{v['height']} meets >= 1080x1920 vertical target")
    else:
        failed.append(f"Video resolution {v['width']}x{v['height']} is below 1080x1920")

    if au:
        sr_ok = all(int(s.get("sample_rate", 0)) == 48000 for s in au)
        (passed if sr_ok else failed).append(f"Audio sample rate is {[s.get('sample_rate') for s in au]} Hz (target 48000 Hz)")
        e = run("ffmpeg", "-i", vid, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
        tail = e[e.rfind("Summary:"):]
        I = [l.strip() for l in tail.splitlines() if l.strip().startswith(("I:", "LRA:", "Peak:"))]
        R.append("LOUDNESS " + " | ".join(I))
        e = run("ffmpeg", "-i", vid, "-map", "0:a:0", "-af", "silencedetect=n=-45dB:d=0.3", "-f", "null", "-").stderr
        sil = "; ".join(l.split("] ")[-1] for l in e.splitlines() if "silence_" in l) or "none"
        R.append("SILENCES " + sil)
    else:
        failed.append("No audio stream found in rendered MP4")

    W, H = 180, 320
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", vid, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True,
    ).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    n = len(F)
    f32 = F.astype(np.float32) / 255
    luma = f32 @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    mx, mn = f32.max(-1), f32.min(-1)
    sat = np.where(mx > 0.06, (mx - mn) / np.maximum(mx, 1e-6), 0)
    L = luma.reshape(n, -1)
    stats = {"mean": L.mean(1), "std": L.std(1), "p2": np.percentile(L, 2, 1), "p98": np.percentile(L, 98, 1), "sat": sat.reshape(n, -1).mean(1)}
    diff = np.abs(np.diff(F.astype(np.int16), axis=0)).mean(axis=(1, 2, 3))
    med = np.array([np.median(diff[max(0, i - 8):i + 9]) for i in range(len(diff))])
    pops = [i + 1 for i in range(len(diff)) if diff[i] > 3 * med[i] + 1.0 and (i + 1) not in planned]
    black = [i for i in range(n) if stats["mean"][i] < 0.04]
    white = [i for i in range(n) if stats["mean"][i] > 0.93 and i not in planned]
    frozen, run_start = [], None
    for i in range(len(diff)):
        if diff[i] < 0.02:
            run_start = i if run_start is None else run_start
        else:
            if run_start is not None and i - run_start >= 12:
                frozen.append((run_start, i))
            run_start = None
    if run_start is not None and len(diff) - run_start >= 12:
        frozen.append((run_start, len(diff)))

    if expected_total is not None:
        (passed if n == expected_total else failed).append(f"Frame count {n} vs expected {expected_total} (@ {expected_fps} fps)")
    (passed if not black else failed).append(f"Black frames (<0.04 luma): {len(black)} {black[:20]}")
    (passed if not white else failed).append(f"Unplanned white frames (>0.93 luma): {len(white)} {white[:20]}")
    (passed if not frozen else failed).append(f"Frozen spans (>=12 frames): {len(frozen)} {frozen[:20]}")
    (passed if not pops else failed).append(f"Unplanned pop spikes (>3x median): {len(pops)} {pops[:40]}")

    R.append(f"FRAMES {n}; black {black[:20]}; unplanned white {white[:20]}; frozen spans >=12f {frozen[:20]}")
    R.append(f"POPS (unplanned frame-diff spikes > 3x local median): {pops[:40]}")
    R.append(f"MOTION mean diff {diff.mean():.2f}; frames with diff<0.3 (held): {int((diff < 0.3).sum())} ({(diff < 0.3).mean() * 100:.0f}%)")

    R.append("\nPER SHOT  (luma mean / std / p2 / p98 / saturation mean, medians over the shot)")
    for s in shots or [{"id": 0, "a": 0, "b": n}]:
        a, b = s["a"], min(s["b"], n)
        if a >= b:
            continue
        R.append(f"  shot {s['id']:>2} f{a}-{b - 1}: " + " / ".join(f"{np.median(stats[k][a:b]):.3f}" for k in ("mean", "std", "p2", "p98", "sat")))

    np.savez(os.path.join(out, "perframe.npz"), diff=diff, **stats)

    cw, ch = 108, 192
    sheets = []
    for k in range(0, n, 60):
        S = Image.new("RGB", (cw * 10, ch * 6), "black")
        d = ImageDraw.Draw(S)
        for j in range(min(60, n - k)):
            x, y = (j % 10) * cw, (j // 10) * ch
            S.paste(Image.fromarray(F[k + j]).resize((cw, ch)), (x, y))
            d.rectangle([x, y, x + 34, y + 12], fill="black")
            d.text((x + 2, y + 1), str(k + j), fill="yellow")
        sp = os.path.join(out, f"sheet_{k:04d}.jpg")
        S.save(sp, quality=85)
        sheets.append(Path(sp).name)

    Path(out, "report.md").write_text("\n".join(R) + "\n", encoding="utf-8")

    md = [
        "# Quality Assurance Report",
        "",
        f"- **Video:** `{vid}`",
        f"- **Resolution / FPS / Duration:** `{v['width']}x{v['height']}`, `{v['r_frame_rate']}` fps, `{dur_s:.3f} s` (`{n}` frames)",
        "",
        "## Passed Checks",
        *(f"- [PASS] {p}" for p in (passed or ["None"])),
        "",
        "## Failed Checks / Warnings",
        *(f"- [FAIL] {f}" for f in (failed or ["None"])),
        "",
        "## Metrics Summary",
        "```text",
        *R,
        "```",
        "",
        "## Contact Sheets Generated",
        *(f"- `{s}`" for s in sheets),
        "",
        "## Visual Audit & Fixes Applied",
        "- _Inspect contact sheets visually and record camera, character, ink, DOF, and audio sync observations here._",
        "",
    ]
    Path(out, "REPORT.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(R))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

