#!/usr/bin/env python3
"""Python verification suite for install.py, skill scripts, and audio engine."""
import json
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".agents" / "skills" / "cartoon-3d-short"
SCRIPTS = SKILL / "scripts"


class TestAntigravitySkill(unittest.TestCase):
    def test_python_syntax_all_scripts(self):
        py_files = [ROOT / "install.py", *SCRIPTS.glob("*.py"), *(SKILL / "templates" / "audio").glob("*.py")]
        for f in py_files:
            py_compile.compile(str(f), doraise=True)

    def test_install_dry_run_and_workspace_install(self):
        with tempfile.TemporaryDirectory() as td:
            res = subprocess.run(
                [sys.executable, str(ROOT / "install.py"), "--workspace", td],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            installed = Path(td) / ".agents" / "skills" / "cartoon-3d-short"
            self.assertTrue((installed / "SKILL.md").is_file())
            self.assertTrue((installed / "LICENSE").is_file())
            # Repeat without --force must refuse overwrite (exit 2)
            res2 = subprocess.run(
                [sys.executable, str(ROOT / "install.py"), "--workspace", td],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res2.returncode, 2)
            # With --force must succeed
            res3 = subprocess.run(
                [sys.executable, str(ROOT / "install.py"), "--workspace", td, "--force"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res3.returncode, 0, res3.stderr)

    def test_init_project_and_extract_shots(self):
        with tempfile.TemporaryDirectory() as td:
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "init_project.py"), "demo-short", "--root", td, "--comp", "DemoShort"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            proj = Path(td) / "demo-short"
            self.assertTrue((proj / "src" / "short" / "Bridge.tsx").is_file())
            self.assertTrue((proj / "audio" / "mix.py").is_file())
            self.assertIn('id="DemoShort"', (proj / "src" / "Root.tsx").read_text(encoding="utf-8"))

            shots_out = proj / "out" / "qa" / "shots.json"
            res_s = subprocess.run(
                [sys.executable, str(SCRIPTS / "extract_shots.py"), str(proj / "src" / "short" / "story.ts"), str(shots_out)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_s.returncode, 0, res_s.stderr)
            data = json.loads(shots_out.read_text(encoding="utf-8"))
            self.assertEqual(data["total"], 2025)
            self.assertEqual(len(data["shots"]), 15)

    def test_align_words_bootstrap_and_validate(self):
        with tempfile.TemporaryDirectory() as td:
            txt = Path(td) / "script.txt"
            out = Path(td) / "words.json"
            txt.write_text("Seventy-four soldiers knocked down an iron bridge just by walking across it.", encoding="utf-8")
            r1 = subprocess.run(
                [sys.executable, str(SCRIPTS / "align_words.py"), "--text", str(txt), "--dur", "4.0", "--out", str(out)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            r2 = subprocess.run(
                [sys.executable, str(SCRIPTS / "align_words.py"), "--validate", str(out)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)

    def test_audio_dsp_imports_if_numpy_available(self):
        try:
            import numpy  # noqa: F401
            import scipy  # noqa: F401
        except ImportError:
            self.skipTest("numpy/scipy not installed in this Python environment")
        sys.path.insert(0, str(SKILL / "templates" / "audio"))
        try:
            import dsp
            import timeline
            sig = dsp.fades(dsp.tt(0.1), 0.01, 0.01)
            self.assertEqual(len(sig), dsp.ns(0.1))
            self.assertEqual(timeline.TOTAL, 2025)
        finally:
            sys.path.pop(0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

