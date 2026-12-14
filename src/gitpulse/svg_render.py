"""README-ready dark-theme SVG dashboard renderer for GitPulse."""

from __future__ import annotations

from html import escape

from .analyzer import RepoHealth


def render_svg(health: RepoHealth) -> str:
    w, h = 760, 270
    max_w = max(health.commits_last_12w or [1]) or 1

    # Build 12-week activity sparkbar
    bars = []
    bar_x0, bar_y0, bar_h_max = 36, 178, 56
    for idx, val in enumerate(health.commits_last_12w):
        bh = max(4, int((val / max_w) * bar_h_max))
        x = bar_x0 + idx * 24
        y = bar_y0 + (bar_h_max - bh)
        color = "#22d3ee" if val > 0 else "#253047"
        bars.append(f'<rect x="{x}" y="{y}" width="16" height="{bh}" rx="4" fill="{color}" />')

    # Hotspots list
    hot_rows = []
    for idx, (fname, cnt) in enumerate(health.hotspots[:5]):
        short_name = fname if len(fname) <= 34 else "..." + fname[-31:]
        y = 148 + idx * 22
        hot_rows.append(
            f'<text x="380" y="{y}" fill="#cbd5e1" font-size="12" font-family="monospace">{escape(short_name)}</text>'
            f'<text x="724" y="{y}" text-anchor="end" fill="#38bdf8" font-size="12" font-family="monospace">{cnt}x</text>'
        )
    if not hot_rows:
        hot_rows.append('<text x="380" y="152" fill="#64748b" font-size="12">No file churn recorded</text>')

    grade_color = "#10b981" if health.grade.startswith("A") else "#38bdf8" if health.grade == "B" else "#f59e0b"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitPulse Dashboard">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f172a" />
      <stop offset="100%" stop-color="#1e1b4b" />
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="16" fill="url(#bg)" stroke="#334155" stroke-width="1.5" />

  <text x="36" y="42" fill="#f8fafc" font-size="20" font-weight="700" font-family="Segoe UI, sans-serif">GitPulse · {escape(health.repo_name)}</text>
  <text x="36" y="64" fill="#94a3b8" font-size="12" font-family="Segoe UI, sans-serif">Repository Health Dashboard · Commits: {health.total_commits} · Authors: {health.total_authors}</text>

  <rect x="636" y="22" width="90" height="48" rx="12" fill="#0b1220" stroke="{grade_color}" stroke-width="1.5" />
  <text x="681" y="46" text-anchor="middle" fill="{grade_color}" font-size="20" font-weight="700" font-family="Segoe UI, sans-serif">{health.grade}</text>
  <text x="681" y="62" text-anchor="middle" fill="#94a3b8" font-size="11" font-family="Segoe UI, sans-serif">{health.health_score}/100</text>

  <rect x="36" y="84" width="154" height="52" rx="10" fill="#111c33" stroke="#1e293b" />
  <text x="50" y="104" fill="#94a3b8" font-size="11" font-family="Segoe UI, sans-serif">Bus Factor</text>
  <text x="50" y="126" fill="#f8fafc" font-size="18" font-weight="700" font-family="Segoe UI, sans-serif">{health.bus_factor}</text>

  <rect x="204" y="84" width="154" height="52" rx="10" fill="#111c33" stroke="#1e293b" />
  <text x="218" y="104" fill="#94a3b8" font-size="11" font-family="Segoe UI, sans-serif">Conventional Commits</text>
  <text x="218" y="126" fill="#f8fafc" font-size="18" font-weight="700" font-family="Segoe UI, sans-serif">{int(health.conventional_ratio * 100)}%</text>

  <text x="36" y="166" fill="#94a3b8" font-size="12" font-weight="600" font-family="Segoe UI, sans-serif">12-Week Commit Pulse (30d active: {health.active_days_30d}d)</text>
  {"".join(bars)}

  <text x="380" y="122" fill="#94a3b8" font-size="12" font-weight="600" font-family="Segoe UI, sans-serif">Top Hotspot Files</text>
  {"".join(hot_rows)}
</svg>
"""
