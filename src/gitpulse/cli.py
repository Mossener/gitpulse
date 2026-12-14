"""CLI entry point for GitPulse."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .analyzer import analyze_repo
from .svg_render import THEMES, render_markdown, render_svg


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="gitpulse",
        description="Analyze a Git repository and generate a README-ready SVG health dashboard.",
    )
    parser.add_argument("repo", nargs="?", default=".", help="Path to Git repository (default: current dir)")
    parser.add_argument("--svg", default="", help="Write SVG dashboard to file path")
    parser.add_argument("--md", default="", help="Write Markdown report to file path")
    parser.add_argument("--theme", choices=sorted(THEMES.keys()), default="dark", help="SVG theme")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    parser.add_argument("--max-commits", type=int, default=1000)
    parser.add_argument("--version", action="version", version=f"gitpulse {__version__}")

    args = parser.parse_args(argv)
    health = analyze_repo(args.repo, max_commits=args.max_commits)

    if args.svg:
        out = Path(args.svg)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_svg(health, theme=args.theme), encoding="utf-8")

    if args.md:
        out_md = Path(args.md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(render_markdown(health), encoding="utf-8")

    if args.json:
        print(json.dumps(health.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"GitPulse Report: {health.repo_name}")
        print(f"  Health Score : {health.health_score}/100 (Grade {health.grade})")
        print(f"  Commits      : {health.total_commits} | Authors: {health.total_authors} | Bus Factor: {health.bus_factor}")
        print(f"  Conventional : {int(health.conventional_ratio * 100)}% | Active Days (30d): {health.active_days_30d}")
        if health.hotspots:
            print("  Hotspot Files:")
            for f, c in health.hotspots:
                print(f"    - {f} ({c}x)")
        if args.svg:
            print(f"  SVG Saved    : {Path(args.svg).resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
