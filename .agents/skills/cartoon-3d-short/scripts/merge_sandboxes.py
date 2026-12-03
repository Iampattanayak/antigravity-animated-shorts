#!/usr/bin/env python3
"""Cross-platform sandbox merger by file ownership with timestamped backup and optional resync."""
import argparse
import filecmp
import shutil
import sys
import time
from pathlib import Path

OWN = {
    "cam": ["story.ts"],
    "world": ["world.ts", "lights.ts", "shade.ts", "grade.ts"],
    "mat": ["paint.ts", "build.ts"],
    "char": ["toon.ts", "cast.ts", "cardshade.ts"],
    "post": ["ink.ts", "Bridge.tsx", "lensblur.ts"],
}


def main():
    ap = argparse.ArgumentParser(description="Merge isolated look-pass sandboxes back into main short folder.")
    ap.add_argument("--project", default=".", help="Project root directory (default: .)")
    ap.add_argument("--short-dir", default="src/short", help="Relative path to main short directory (default: src/short)")
    ap.add_argument("--owners", default=",".join(OWN), help="Comma-separated owners to merge (default: all)")
    ap.add_argument("--resync", action="store_true", help="Re-sync main files back into all sandbox folders after merge")
    args = ap.parse_args()

    root = Path(args.project).resolve()
    main_dir = root / args.short_dir
    if not main_dir.exists():
        print(f"Main short directory not found: {main_dir}", file=sys.stderr)
        return 1

    which = [w.strip() for w in args.owners.split(",") if w.strip()]
    for w in which:
        if w not in OWN:
            print(f"Unknown owner '{w}'. Valid: {', '.join(OWN)}", file=sys.stderr)
            return 1

    bak = root / "backup" / time.strftime(f"{main_dir.name}_%Y%m%d_%H%M%S")
    shutil.copytree(main_dir, bak)
    print(f"Backup -> {bak}")

    for box in which:
        src_dir = main_dir.parent / f"{main_dir.name}_{box}"
        if not src_dir.exists():
            print(f"  {box}: sandbox {src_dir} missing (skipped)")
            continue
        for fname in OWN[box]:
            a, b = src_dir / fname, main_dir / fname
            if not a.exists():
                print(f"  {box}: {fname} not in sandbox (skipped)")
                continue
            if b.exists() and filecmp.cmp(a, b, shallow=False):
                print(f"  {box}: {fname} unchanged")
                continue
            shutil.copy2(a, b)
            print(f"  {box}: {fname} -> {main_dir.name}")

    if args.resync:
        for box in OWN:
            dst_dir = main_dir.parent / f"{main_dir.name}_{box}"
            if dst_dir.exists():
                for f in main_dir.iterdir():
                    if f.is_file():
                        shutil.copy2(f, dst_dir / f.name)
                print(f"  resynced -> {dst_dir.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

