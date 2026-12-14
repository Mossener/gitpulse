"""README-ready SVG (multi-theme) and Markdown report renderers for GitPulse."""

from __future__ import annotations

from html import escape

from .analyzer import RepoHealth

THEMES = {
    "dark": {
        "bg1": "#0f172a",
        "bg2": "#1e1b4b",
        "card": "#111c33",
        "border": "#334155",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "accent": "#22d3ee",
        "bar_empty": "#253047",
    },
    "light": {
        "bg1": "#f8fafc",
        "bg2": "#eef2ff",
        "card": "#ffffff",
        "border": "#cbd5e1",
        "text": "#0f172a",
        "muted": "#475569",
        "accent": "#4f46e5",
        "bar_empty": "#e2e8f0",
    },
    "matrix": {
        "bg1": "#030b06",
        "bg2": "#071a0e",
        "card": "#06150c",
        "border": "#14532d",
        "text": "#dcfce7",
        "muted": "#4ade80",
        "accent": "#22c55e",
        "bar_empty": "#0b2917",
    },
}


def render_svg(health: RepoHealth, theme: str = "dark") -> str:
    t = THEMES.get(theme, THEMES["dark"])
    w, h = 760, 270
    max_w = max(health.commits_last_12w or [1]) or 1

    bars = []
    bar_x0, bar_y0, bar_h_max = 36, 178, 56
    for idx, val in enumerate(health.commits_last_12w):
        bh = max(4, int((val / max_w) * bar_h_max))
        x = bar_x0 + idx * 24
        y = bar_y0 + (bar_h_max - bh)
        color = t["accent"] if val > 0 else t["bar_empty"]
        bars.append(f'<rect x="{x}" y="{y}" width="16" height="{bh}" rx="4" fill="{color}" />')

    hot_rows = []
    for idx, (fname, cnt) in enumerate(health.hotspots[:5]):
        short_name = fname if len(fname) <= 34 else "..." + fname[-31:]
        y = 148 + idx * 22
        hot_rows.append(
            f'<text x="380" y="{y}" fill="{t["text"]}" font-size="12" font-family="monospace">{escape(short_name)}</text>'
            f'<text x="724" y="{y}" text-anchor="end" fill="{t["accent"]}" font-size="12" font-family="monospace">{cnt}x</text>'
        )
    if not hot_rows:
        hot_rows.append(f'<text x="380" y="152" fill="{t["muted"]}" font-size="12">No file churn recorded</text>')

    grade_color = "#10b981" if health.grade.startswith("A") else "#38bdf8" if health.grade == "B" else "#f59e0b"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitPulse Dashboard">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t["bg1"]}" />
      <stop offset="100%" stop-color="{t["bg2"]}" />
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="16" fill="url(#bg)" stroke="{t["border"]}" stroke-width="1.5" />

  <text x="36" y="42" fill="{t["text"]}" font-size="20" font-weight="700" font-family="Segoe UI, sans-serif">GitPulse · {escape(health.repo_name)}</text>
  <text x="36" y="64" fill="{t["muted"]}" font-size="12" font-family="Segoe UI, sans-serif">Commits: {health.total_commits} · Authors: {health.total_authors} · Night-Owl: {int(health.night_owl_ratio * 100)}%</text>

  <rect x="636" y="22" width="90" height="48" rx="12" fill="{t["card"]}" stroke="{grade_color}" stroke-width="1.5" />
  <text x="681" y="46" text-anchor="middle" fill="{grade_color}" font-size="20" font-weight="700" font-family="Segoe UI, sans-serif">{health.grade}</text>
  <text x="681" y="62" text-anchor="middle" fill="{t["muted"]}" font-size="11" font-family="Segoe UI, sans-serif">{health.health_score}/100</text>

  <rect x="36" y="84" width="154" height="52" rx="10" fill="{t["card"]}" stroke="{t["border"]}" />
  <text x="50" y="104" fill="{t["muted"]}" font-size="11" font-family="Segoe UI, sans-serif">Bus Factor</text>
  <text x="50" y="126" fill="{t["text"]}" font-size="18" font-weight="700" font-family="Segoe UI, sans-serif">{health.bus_factor}</text>

  <rect x="204" y="84" width="154" height="52" rx="10" fill="{t["card"]}" stroke="{t["border"]}" />
  <text x="218" y="104" fill="{t["muted"]}" font-size="11" font-family="Segoe UI, sans-serif">Conventional Commits</text>
  <text x="218" y="126" fill="{t["text"]}" font-size="18" font-weight="700" font-family="Segoe UI, sans-serif">{int(health.conventional_ratio * 100)}%</text>

  <text x="36" y="166" fill="{t["muted"]}" font-size="12" font-weight="600" font-family="Segoe UI, sans-serif">12-Week Commit Pulse (30d active: {health.active_days_30d}d)</text>
  {"".join(bars)}

  <text x="380" y="122" fill="{t["muted"]}" font-size="12" font-weight="600" font-family="Segoe UI, sans-serif">Top Hotspot Files</text>
  {"".join(hot_rows)}
</svg>
"""


def render_markdown(health: RepoHealth) -> str:
    lines = [
        f"# GitPulse Report: `{health.repo_name}`",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Health Score | **{health.health_score}/100 ({health.grade})** |",
        f"| Total Commits | {health.total_commits} |",
        f"| Authors / Bus Factor | {health.total_authors} / {health.bus_factor} |",
        f"| Conventional Commits | {int(health.conventional_ratio * 100)}% |",
        f"| Active Days (30d) | {health.active_days_30d} |",
        f"| Night-Owl Ratio (23:00-05:00) | {int(health.night_owl_ratio * 100)}% |",
        "",
        "## Top Hotspot Files",
    ]
    for f, c in health.hotspots:
        lines.append(f"- `{f}` — {c} touches")
    if not health.hotspots:
        lines.append("- None")
    return chr(10).join(lines) + chr(10)
