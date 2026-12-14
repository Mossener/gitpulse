"""Unit tests for GitPulse analyzer and SVG renderer."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from gitpulse.analyzer import analyze_repo
from gitpulse.svg_render import THEMES, render_markdown, render_svg


class TestGitPulse(unittest.TestCase):
    def test_analyze_and_render_svg(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Alice"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "alice@example.com"], check=True)

            (repo / "app.py").write_text("print('v1')", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "feat: initial app"], check=True, capture_output=True)

            (repo / "app.py").write_text("print('v2')", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "fix: improve output"], check=True, capture_output=True)

            health = analyze_repo(repo)
            self.assertEqual(health.total_commits, 2)
            self.assertEqual(health.bus_factor, 1)
            self.assertEqual(health.conventional_ratio, 1.0)
            self.assertEqual(health.hotspots[0][0], "app.py")

            for theme_name in THEMES:
                svg = render_svg(health, theme=theme_name)
                self.assertIn("<svg", svg)
                self.assertIn("GitPulse", svg)
                self.assertIn("app.py", svg)

            md = render_markdown(health)
            self.assertIn("# GitPulse Report:", md)
            self.assertIn("app.py", md)


if __name__ == "__main__":
    unittest.main()
