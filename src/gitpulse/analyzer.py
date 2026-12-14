"""Git repository health analyzer for GitPulse."""

from __future__ import annotations

import re
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

CONVENTIONAL_RE = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([^)]+\))?!?:\s+.+"
)


@dataclass
class RepoHealth:
    repo_name: str
    total_commits: int
    total_authors: int
    bus_factor: int
    top_author_share: float
    conventional_ratio: float
    active_days_30d: int
    commits_last_12w: list[int] = field(default_factory=list)
    hotspots: list[tuple[str, int]] = field(default_factory=list)
    top_authors: list[tuple[str, int]] = field(default_factory=list)
    night_owl_ratio: float = 0.0
    health_score: int = 0
    grade: str = "B"

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo_name": self.repo_name,
            "total_commits": self.total_commits,
            "total_authors": self.total_authors,
            "bus_factor": self.bus_factor,
            "top_author_share": round(self.top_author_share, 3),
            "conventional_ratio": round(self.conventional_ratio, 3),
            "active_days_30d": self.active_days_30d,
            "commits_last_12w": self.commits_last_12w,
            "hotspots": [{"file": f, "touches": c} for f, c in self.hotspots],
            "top_authors": [{"author": a, "commits": c} for a, c in self.top_authors],
            "night_owl_ratio": round(self.night_owl_ratio, 3),
            "health_score": self.health_score,
            "grade": self.grade,
        }


def _run_git(repo: Path, args: list[str]) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def _compute_bus_factor(author_counts: Counter[str]) -> tuple[int, float]:
    total = sum(author_counts.values())
    if total == 0:
        return 0, 0.0
    ordered = author_counts.most_common()
    top_share = ordered[0][1] / total
    acc = 0
    bf = 0
    for _, cnt in ordered:
        acc += cnt
        bf += 1
        if acc / total >= 0.5:
            break
    return bf, top_share


def analyze_repo(repo_path: str | Path, *, max_commits: int = 1000) -> RepoHealth:
    repo = Path(repo_path).resolve()
    raw = _run_git(
        repo,
        [
            "log",
            f"-n{max_commits}",
            "--pretty=format:COMMIT|%an|%at|%s",
            "--name-only",
        ],
    )

    authors: Counter[str] = Counter()
    files: Counter[str] = Counter()
    total_commits = 0
    conventional_hits = 0
    now = datetime.now(timezone.utc)
    cutoff_30d = now - timedelta(days=30)
    active_days: set[str] = set()
    weekly = [0] * 12
    night_commits = 0

    for line in raw.splitlines():
        if line.startswith("COMMIT|"):
            parts = line.split("|", 3)
            if len(parts) < 4:
                continue
            _, author, ts_str, subject = parts
            total_commits += 1
            authors[author] += 1
            if CONVENTIONAL_RE.match(subject.strip()):
                conventional_hits += 1
            try:
                dt = datetime.fromtimestamp(int(ts_str), tz=timezone.utc).astimezone()
                if dt.hour >= 23 or dt.hour < 5:
                    night_commits += 1
                if dt >= cutoff_30d:
                    active_days.add(dt.strftime("%Y-%m-%d"))
                delta_weeks = int((now - dt).days // 7)
                if 0 <= delta_weeks < 12:
                    weekly[11 - delta_weeks] += 1
            except ValueError:
                pass
        else:
            cleaned = line.strip()
            if cleaned:
                files[cleaned] += 1

    bus_factor, top_share = _compute_bus_factor(authors)
    conv_ratio = (conventional_hits / total_commits) if total_commits else 0.0

    # Weighted health score (0-100)
    score = 0
    score += min(30, int(conv_ratio * 30))
    score += min(25, active_days_score(len(active_days)))
    score += min(25, 10 + bus_factor * 5) if total_commits else 0
    score += min(20, 20 if total_commits >= 20 else total_commits)
    score = max(0, min(100, score))

    grade = "A+" if score >= 90 else "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "D"

    return RepoHealth(
        repo_name=repo.name,
        total_commits=total_commits,
        total_authors=len(authors),
        bus_factor=bus_factor,
        top_author_share=top_share,
        conventional_ratio=conv_ratio,
        active_days_30d=len(active_days),
        commits_last_12w=weekly,
        hotspots=files.most_common(5),
        top_authors=authors.most_common(5),
        night_owl_ratio=(night_commits / total_commits) if total_commits else 0.0,
        health_score=score,
        grade=grade,
    )


def active_days_score(days: int) -> int:
    if days >= 15:
        return 25
    if days >= 7:
        return 20
    if days >= 3:
        return 14
    if days >= 1:
        return 10
    return 0
