#!/usr/bin/env python3
"""Extract shot ranges, crossfades, flashes, planned cuts, and impact kicks from story.ts into shots.json."""
import argparse
import json
import re
import sys
from pathlib import Path


def parse_story(src: str) -> dict:
    total_m = re.search(r"export\s+const\s+TOTAL\s*=\s*(\d+)", src)
    total = int(total_m.group(1)) if total_m else None

    fps_m = re.search(r"export\s+const\s+FPS\s*=\s*(\d+)", src)
    fps = int(fps_m.group(1)) if fps_m else 30

    consts = {k: float(v) for k, v in re.findall(r"(?:export\s+)?const\s+([A-Z][A-Z0-9_]*)\s*=\s*([\d.]+)", src)}

    shots = []
    for sid, a, b in re.findall(r"\{\s*id:\s*(\d+)\s*,\s*a:\s*(\d+)\s*,\s*b:\s*(\w+)", src):
        b_val = int(b) if b.isdigit() else (total if b == "TOTAL" and total is not None else int(consts.get(b, 0)))
        shots.append({"id": int(sid), "a": int(a), "b": b_val})

    xfade_m = re.search(r"XFADE[^=]*=\s*\{([^}]*)\}", src)
    xf_map = {int(k): int(v) for k, v in re.findall(r"(\d+)\s*:\s*(\d+)", xfade_m.group(1))} if xfade_m else {}
    xfade = [[s["a"] - xf_map[s["id"]] // 2, s["a"] + xf_map[s["id"]] // 2] for s in shots if s["id"] in xf_map]

    flash_m = re.search(r"FLASH_AT\s*=\s*(\d+)", src)
    flash = [int(flash_m.group(1)), int(flash_m.group(1)) + 4] if flash_m else None

    cuts = [[int(f), int(f)] for f in re.findall(r"\{\s*f:\s*(\d+)\s*,\s*cut:\s*true", src)]

    kicks = []
    kicks_m = re.search(r"const\s+KICKS[^=]*=\s*\[(.*?)\];", src, re.S)
    if kicks_m:
        for t0, _ in re.findall(r"\[\s*([A-Za-z0-9_.]+)\s*,\s*([\d.]+)\s*\]", kicks_m.group(1)):
            sec = consts[t0] if t0 in consts else float(t0)
            f0 = round(sec * fps)
            kicks.append([f0, f0 + 8])

    out = {"fps": fps, "total": total, "shots": shots, "xfade": xfade, "planned": cuts + kicks}
    if flash:
        out["flash"] = flash
    return out


def main():
    ap = argparse.ArgumentParser(description="Generate shots.json from a story.ts timeline.")
    ap.add_argument("story_ts", nargs="?", default="src/short/story.ts", help="Path to story.ts")
    ap.add_argument("out_json", nargs="?", default="out/qa/shots.json", help="Output JSON path")
    args = ap.parse_args()

    story_path = Path(args.story_ts)
    if not story_path.exists():
        print(f"story.ts not found: {story_path}", file=sys.stderr)
        return 1

    data = parse_story(story_path.read_text(encoding="utf-8"))
    out_path = Path(args.out_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(data['shots'])} shots, {len(data['xfade'])} xfades, {len(data['planned'])} planned cuts/kicks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

