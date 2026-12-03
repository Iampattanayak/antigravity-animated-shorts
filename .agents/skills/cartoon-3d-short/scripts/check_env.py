#!/usr/bin/env python3
"""Cross-platform environment, dependency, and disk-space audit for cartoon-3d-short."""
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def run_ver(cmd):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        out = (p.stdout or p.stderr or "").strip().splitlines()
        return p.returncode == 0, (out[0] if out else "ok")
    except Exception as exc:
        return False, str(exc)


def find_chrome():
    candidates = []
    if os.environ.get("CHROME_PATH"):
        candidates.append(os.environ["CHROME_PATH"])
    sysname = platform.system()
    if sysname == "Windows":
        candidates += [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
            r"C:\Program Files\Chromium\Application\chrome.exe",
        ]
    elif sysname == "Darwin":
        candidates += [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    else:
        for name in ("google-chrome", "chromium", "chromium-browser"):
            w = shutil.which(name)
            if w:
                candidates.append(w)
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None


def main():
    print(f"OS: {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python: {sys.version.split()[0]} ({sys.executable})")

    checks = []
    for label, cmd in [
        ("node", ["node", "--version"]),
        ("npm", ["npm", "--version"]),
        ("ffmpeg", ["ffmpeg", "-version"]),
        ("ffprobe", ["ffprobe", "-version"]),
    ]:
        ok, msg = run_ver(cmd)
        checks.append((label, ok, msg))

    for mod in ("numpy", "scipy", "PIL"):
        spec = importlib.util.find_spec(mod)
        ok = spec is not None
        ver = "installed" if ok else "missing"
        if ok:
            try:
                m = __import__(mod)
                ver = getattr(m, "__version__", "installed")
            except Exception:
                pass
        checks.append((f"py:{mod}", ok, ver))

    chrome = find_chrome()
    checks.append(("chrome/chromium", chrome is not None, chrome or "not found (Remotion may download headless shell)"))

    tmp_dir = Path(os.environ.get("REMOTION_TMP") or os.environ.get("TEMP") or os.environ.get("TMP") or "/tmp")
    probe_dir = tmp_dir if tmp_dir.exists() else Path.cwd()
    usage = shutil.disk_usage(probe_dir)
    free_gb = usage.free / (1024 ** 3)
    checks.append(("disk_free(REMOTION_TMP)", free_gb >= 4.0, f"{free_gb:.1f} GB free at {probe_dir}"))

    print("\nDependency Check:")
    missing_core = 0
    for name, ok, info in checks:
        status = "OK" if ok else "WARN/MISSING"
        print(f"  [{status:12}] {name:24} {info}")
        if not ok and name in ("node", "npm", "ffmpeg", "ffprobe", "py:numpy", "py:scipy", "py:PIL"):
            missing_core += 1

    if missing_core:
        print(f"\nNote: {missing_core} core runtime/package(s) missing. See docs/INSTALLATION.md.")
        return 1
    print("\nAll core dependencies are present.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

