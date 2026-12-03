#!/usr/bin/env python3
"""Cross-platform REMOTION_TMP disk monitor and safe stale-bundle inspector.

Never deletes files unless explicitly invoked with `--clean --yes`, and skips anything modified recently
that could belong to an active Remotion render.
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

STALE_PREFIXES = ("remotion-webpack-bundle-", "puppeteer_dev_chrome_profile-")


def dir_size(p: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(p, onerror=lambda _e: None):
        for f in files:
            try:
                total += (Path(root) / f).stat().st_size
            except OSError:
                pass
    return total


def resolve_tmp(cli_tmp: str | None) -> Path:
    raw = cli_tmp or os.environ.get("REMOTION_TMP") or os.environ.get("TEMP") or os.environ.get("TMP") or "/tmp"
    return Path(raw).expanduser().resolve()


def main():
    ap = argparse.ArgumentParser(description="Inspect or safely clean stale Remotion temp directories.")
    ap.add_argument("--tmp", help="Override temp directory (default: $REMOTION_TMP or OS temp)")
    ap.add_argument("--min-age-hours", type=float, default=2.0, help="Only treat folders older than this as stale (default: 2h)")
    ap.add_argument("--clean", action="store_true", help="Remove stale Remotion/Puppeteer folders (requires --yes)")
    ap.add_argument("--yes", action="store_true", help="Confirm deletion of stale folders")
    args = ap.parse_args()

    tmp = resolve_tmp(args.tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    du = shutil.disk_usage(tmp)
    print(f"Temp directory: {tmp}")
    print(f"Disk free: {du.free / (1024 ** 3):.2f} GB / {du.total / (1024 ** 3):.2f} GB")
    if du.free < 4 * (1024 ** 3):
        print("WARNING: Less than 4 GB free. Remotion bundles copy public/ (~1.3 GB with assets). Set REMOTION_TMP to a larger drive.")

    now = time.time()
    cutoff = args.min_age_hours * 3600.0
    found = []
    for entry in tmp.iterdir():
        if entry.is_dir() and entry.name.startswith(STALE_PREFIXES):
            age_s = now - entry.stat().st_mtime
            sz = dir_size(entry)
            found.append((entry, sz, age_s))

    if not found:
        print("No Remotion/Puppeteer temp folders found.")
        return 0

    total_bytes = sum(x[1] for x in found)
    print(f"Found {len(found)} Remotion/Puppeteer temp folder(s), total {total_bytes / (1024 ** 3):.2f} GB:")
    for entry, sz, age_s in sorted(found, key=lambda x: -x[1]):
        tag = "STALE" if age_s >= cutoff else "RECENT(keep)"
        print(f"  [{tag:12}] {sz / (1024 ** 2):8.1f} MB  age {age_s / 3600:5.1f} h  {entry.name}")

    if not args.clean:
        print("\nTo clean stale folders older than --min-age-hours after confirming with the user:")
        print("  python temp_manager.py --clean --yes")
        return 0

    if not args.yes:
        print("\nRefusing to delete without --yes confirmation.", file=sys.stderr)
        return 2

    removed = 0
    for entry, sz, age_s in found:
        if age_s < cutoff:
            print(f"Skipping recent folder (may be in use): {entry.name}")
            continue
        shutil.rmtree(entry, ignore_errors=False)
        removed += sz
        print(f"Removed {entry.name} ({sz / (1024 ** 2):.1f} MB)")
    print(f"Freed {removed / (1024 ** 3):.2f} GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())

