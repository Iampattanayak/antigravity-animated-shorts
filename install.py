#!/usr/bin/env python3
"""Cross-platform installer for the Antigravity `cartoon-3d-short` Agent Skill.

Supports:
  - Workspace installation: <workspace>/.agents/skills/cartoon-3d-short/
  - Global installation:    ~/.gemini/config/skills/cartoon-3d-short/

Zero external dependencies (Python 3 stdlib only), no admin privileges required.
Never silently overwrites existing installations without --force.
"""
import argparse
import platform
import re
import shutil
import sys
from pathlib import Path

SKILL_NAME = "cartoon-3d-short"
SKIP_NAMES = {"__pycache__", "_cache", ".DS_Store", "Thumbs.db", "frames", "sheets"}


def find_source_skill(repo_root: Path) -> Path:
    src = repo_root / ".agents" / "skills" / SKILL_NAME
    if src.is_dir() and (src / "SKILL.md").is_file():
        return src
    raise FileNotFoundError(f"Could not find source skill at {src}")


def validate_skill(skill_dir: Path) -> list[str]:
    errors = []
    manifest = skill_dir / "SKILL.md"
    if not manifest.is_file():
        return [f"Missing SKILL.md in {skill_dir}"]

    text = manifest.read_text(encoding="utf-8")
    fm = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not fm:
        errors.append("SKILL.md missing valid YAML frontmatter delimited by ---")
    else:
        body = fm.group(1)
        name_m = re.search(r"^name:\s*(.+)$", body, re.M)
        desc_m = re.search(r"^description:\s*(.+)$", body, re.M)
        if not name_m or name_m.group(1).strip().strip('"\'') != SKILL_NAME:
            errors.append(f"SKILL.md frontmatter 'name' must be '{SKILL_NAME}'")
        if not desc_m or len(desc_m.group(1).strip()) < 20:
            errors.append("SKILL.md frontmatter 'description' must be non-empty")

    for req_dir in ("templates/bridge", "templates/audio", "references", "scripts", "docs"):
        if not (skill_dir / req_dir).is_dir():
            errors.append(f"Missing required directory: {req_dir}")

    bridge_files = list((skill_dir / "templates" / "bridge").glob("*.ts*"))
    if len(bridge_files) < 13:
        errors.append(f"Expected 13 bridge engine files in templates/bridge, found {len(bridge_files)}")

    return errors


def copy_skill(src: Path, dst: Path):
    def ignore_fn(_dir, names):
        return [n for n in names if n in SKIP_NAMES]

    shutil.copytree(src, dst, ignore=ignore_fn, dirs_exist_ok=True)


def main():
    ap = argparse.ArgumentParser(description=f"Install the Antigravity '{SKILL_NAME}' skill.")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--workspace", nargs="?", const=".", metavar="DIR", help="Install into <DIR>/.agents/skills/cartoon-3d-short/")
    mode.add_argument("--global", dest="global_install", action="store_true", help="Install into ~/.gemini/config/skills/cartoon-3d-short/")
    ap.add_argument("--force", action="store_true", help="Overwrite an existing installation")
    ap.add_argument("--dry-run", action="store_true", help="Validate and print destination without writing files")
    args = ap.parse_args()

    repo_root = Path(__file__).resolve().parent
    src = find_source_skill(repo_root)

    print(f"Platform: {platform.system()} {platform.release()} ({platform.machine()})")
    errors = validate_skill(src)
    if errors:
        print("Source skill validation FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"Validated source skill: {src}")

    if args.global_install:
        dst = Path.home() / ".gemini" / "config" / "skills" / SKILL_NAME
        scope = "Global"
    else:
        ws = Path(args.workspace).expanduser().resolve()
        dst = ws / ".agents" / "skills" / SKILL_NAME
        scope = "Workspace"

    print(f"Install scope: {scope}")
    print(f"Destination:   {dst}")

    if args.dry_run:
        print("Dry-run complete. No files written.")
        return 0

    if src.resolve() == dst.resolve():
        print("Destination is the source repository directory itself; already installed in workspace.")
        return 0

    if dst.exists():
        if not args.force:
            print(f"Installation already exists at {dst}. Re-run with --force to overwrite.", file=sys.stderr)
            return 2
        shutil.rmtree(dst)

    dst.parent.mkdir(parents=True, exist_ok=True)
    copy_skill(src, dst)

    license_src = repo_root / "LICENSE"
    if license_src.is_file():
        shutil.copy2(license_src, dst / "LICENSE")

    post_errors = validate_skill(dst)
    if post_errors:
        print("Post-install validation FAILED:", file=sys.stderr)
        for e in post_errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"\nInstalled '{SKILL_NAME}' successfully to:\n  {dst}")
    print("\nTo refresh skills in Antigravity:")
    print("  1. Open or reload your workspace in Antigravity IDE / Antigravity App.")
    print("  2. Start a new conversation (or reload window) so Antigravity re-discovers skills.")
    print(f"  3. Ask: \"Use the {SKILL_NAME} skill to create a cinematic animated short about ...\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())

