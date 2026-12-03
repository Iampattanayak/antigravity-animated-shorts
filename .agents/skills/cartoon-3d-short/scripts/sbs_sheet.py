#!/usr/bin/env python3
"""Side-by-side review sheet: row 1 = our frames, row 2 = reference frames, scaled to uniform height."""
import sys
from PIL import Image


def main():
    args = sys.argv[1:]
    if len(args) < 3:
        print("Usage: python sbs_sheet.py out.jpg --ours a.jpg b.jpg ... [--ref r1.jpg r2.jpg ...] [--h 640]")
        return 1

    out, rows, cur, h = args[0], {"--ours": [], "--ref": []}, None, 640
    i = 1
    while i < len(args):
        a = args[i]
        if a in rows:
            cur = a
        elif a == "--h":
            h = int(args[i + 1])
            i += 1
        elif cur is not None:
            rows[cur].append(a)
        i += 1

    def build_row(paths):
        ims = [Image.open(p).convert("RGB") for p in paths]
        ims = [im.resize((round(im.width * h / im.height), h), Image.LANCZOS) for im in ims]
        r = Image.new("RGB", (sum(im.width for im in ims) + 8 * (len(ims) - 1), h), "white")
        x = 0
        for im in ims:
            r.paste(im, (x, 0))
            x += im.width + 8
        return r

    rs = [build_row(rows[k]) for k in ("--ours", "--ref") if rows[k]]
    if not rs:
        print("No input frames provided.", file=sys.stderr)
        return 1

    w = max(r.width for r in rs)
    sheet = Image.new("RGB", (w, sum(r.height for r in rs) + 16 * (len(rs) - 1)), "white")
    y = 0
    for r in rs:
        sheet.paste(r, (0, y))
        y += r.height + 16
    sheet.save(out, quality=88)
    print(out, sheet.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())

