#!/usr/bin/env python3
"""Scaffold an isolated cartoon-3d-short project directory without modifying templates/."""
import argparse
import json
import shutil
import sys
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parent.parent
TPL_DIR = SKILL_DIR / "templates"


def copy_tree_files(src: Path, dst: Path, force: bool):
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        if item.name in ("__pycache__", "_cache"):
            continue
        target = dst / item.name
        if item.is_dir():
            copy_tree_files(item, target, force)
        elif force or not target.exists():
            shutil.copy2(item, target)


def main():
    ap = argparse.ArgumentParser(description="Create a new isolated cartoon-3d-short project.")
    ap.add_argument("name", help="Project directory name (e.g. broughton-bridge)")
    ap.add_argument("--root", default="projects", help="Parent directory for projects (default: projects)")
    ap.add_argument("--comp", default="ShortComposition", help="Remotion Composition ID (default: ShortComposition)")
    ap.add_argument("--force", action="store_true", help="Overwrite existing project files")
    args = ap.parse_args()

    proj = Path(args.root).resolve() / args.name
    if proj.exists() and not args.force:
        print(f"Project already exists: {proj}\nUse --force to overwrite template files.", file=sys.stderr)
        return 1

    for d in (
        "voice",
        "audio/stems",
        "src/short",
        "assets",
        "public",
        "out/previews",
        "out/renders",
        "out/qa",
        "final/project-source",
    ):
        (proj / d).mkdir(parents=True, exist_ok=True)

    copy_tree_files(TPL_DIR / "bridge", proj / "src" / "short", force=True)
    copy_tree_files(TPL_DIR / "audio", proj / "audio", force=True)

    pkg = json.loads((TPL_DIR / "project_package.json").read_text(encoding="utf-8"))
    pkg["name"] = args.name.lower().replace(" ", "-")
    (proj / "package.json").write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(TPL_DIR / "project_tsconfig.json", proj / "tsconfig.json")
    shutil.copy2(TPL_DIR / "project_index.ts", proj / "src" / "index.ts")

    root_tsx = (TPL_DIR / "project_Root.tsx").read_text(encoding="utf-8").replace('id="BridgeShort"', f'id="{args.comp}"')
    (proj / "src" / "Root.tsx").write_text(root_tsx, encoding="utf-8")

    (proj / "SCRIPT.md").write_text(
        f"# {args.name}\n\n"
        "- **Logline:** <1-sentence premise>\n"
        "- **Target duration:** 60 s (~222 words at 3.7 words/s)\n"
        "- **Sources:**\n  - <source URL or citation>\n\n"
        "## Verified Facts\n- <fact 1>\n\n"
        "## Character List\n- <character 1>\n\n"
        "## Visual Storytelling Notes\n- <note>\n\n"
        "## Narration\n<8-beat original script>\n",
        encoding="utf-8",
    )
    (proj / "PLAN.md").write_text(
        f"# Storyboard & Shot Plan: {args.name}\n\n"
        "| Shot | Frames | Light | Camera & Motion | DOF | Action | Audio Cues |\n"
        "|---|---|---|---|---|---|---|\n"
        "| 1 | 0-130 | day | Wide -> MS push-in | 15 | Hook | Hook theme + ambience |\n",
        encoding="utf-8",
    )
    (proj / "final" / "production-notes.md").write_text(
        f"# Production Notes: {args.name}\n\n"
        "- Composition ID: `{args.comp}`\n"
        "- Base Resolution: 1080x1920 @ 30 fps\n"
        "- Export Target: 1440x2560 H.264 CRF 16 (`--scale 1.3333`)\n",
        encoding="utf-8",
    )

    print(f"Initialized project at: {proj}")
    print(f"Composition ID: {args.comp}")
    print("Next steps:")
    print(f"  1. cd \"{proj}\" ; npm install")
    print("  2. Research topic -> edit SCRIPT.md -> generate voice/voice.wav + voice/words.json")
    print("  3. Plan shots in PLAN.md & src/short/story.ts")
    return 0


if __name__ == "__main__":
    sys.exit(main())

