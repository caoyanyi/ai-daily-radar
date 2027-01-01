"""Snapshot storage and day-over-day report comparison."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .models import RadarReport, RepoItem


@dataclass
class StarChange:
    repo: RepoItem
    previous_stars: int
    current_stars: int

    @property
    def delta(self) -> int:
        return self.current_stars - self.previous_stars


@dataclass
class TrendDiff:
    previous_generated_at: str
    current_generated_at: str
    added_repos: list[RepoItem] = field(default_factory=list)
    removed_repos: list[RepoItem] = field(default_factory=list)
    star_changes: list[StarChange] = field(default_factory=list)
    added_news: list[str] = field(default_factory=list)
    removed_news: list[str] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return any(
            [
                self.added_repos,
                self.removed_repos,
                self.star_changes,
                self.added_news,
                self.removed_news,
            ]
        )


def _snapshot_stamp(generated_at: str) -> str:
    try:
        parsed = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
        return parsed.astimezone().strftime("%Y%m%dT%H%M%S")
    except ValueError:
        return datetime.now().astimezone().strftime("%Y%m%dT%H%M%S")


def save_snapshot(report: RadarReport, snapshot_dir: str | Path) -> Path:
    directory = Path(snapshot_dir)
    directory.mkdir(parents=True, exist_ok=True)
    stem = f"snapshot-{_snapshot_stamp(report.generated_at)}"
    path = directory / f"{stem}.json"
    counter = 1
    while path.exists():
        path = directory / f"{stem}_{counter:03d}.json"
        counter += 1
    path.write_text(json.dumps(report.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_snapshot(path: str | Path) -> RadarReport:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return RadarReport.from_dict(data)


def list_snapshots(snapshot_dir: str | Path) -> list[Path]:
    directory = Path(snapshot_dir)
    if not directory.exists():
        return []
    return sorted(directory.glob("snapshot-*.json"))


def latest_snapshot(snapshot_dir: str | Path, exclude: str | Path | None = None) -> Path | None:
    snapshots = list_snapshots(snapshot_dir)
    if exclude is not None:
        excluded = Path(exclude).resolve()
        snapshots = [path for path in snapshots if path.resolve() != excluded]
    return snapshots[-1] if snapshots else None


def compare_reports(current: RadarReport, previous: RadarReport) -> TrendDiff:
    previous_repos = {repo.full_name: repo for repo in previous.repos}
    current_repos = {repo.full_name: repo for repo in current.repos}

    added_repos = [repo for repo in current.repos if repo.full_name not in previous_repos]
    removed_repos = [previous_repos[name] for name in previous_repos.keys() - current_repos.keys()]

    star_changes: list[StarChange] = []
    for name, repo in current_repos.items():
        old = previous_repos.get(name)
        if old is not None and repo.stars != old.stars:
            star_changes.append(StarChange(repo=repo, previous_stars=old.stars, current_stars=repo.stars))
    star_changes.sort(key=lambda change: change.delta, reverse=True)

    previous_news = {item.url: item for item in previous.news}
    current_news = {item.url: item for item in current.news}
    added_news = [item.title for item in current.news if item.url not in previous_news]
    removed_news = [previous_news[url].title for url in previous_news.keys() - current_news.keys()]

    return TrendDiff(
        previous_generated_at=previous.generated_at,
        current_generated_at=current.generated_at,
        added_repos=added_repos,
        removed_repos=removed_repos,
        star_changes=star_changes,
        added_news=added_news,
        removed_news=removed_news,
    )


def render_trend(diff: TrendDiff, limit: int = 5) -> str:
    lines = [
        "## Trend Changes",
        "",
        f"Compared with snapshot generated at {diff.previous_generated_at}.",
        "",
    ]
    if not diff.has_changes:
        lines.append("No snapshot differences detected.")
        return "\n".join(lines)

    lines.append(f"- New repositories: {len(diff.added_repos)}")
    lines.append(f"- Removed repositories: {len(diff.removed_repos)}")
    lines.append(f"- Star count changes: {len(diff.star_changes)}")
    lines.append(f"- New news items: {len(diff.added_news)}")
    lines.append(f"- Removed news items: {len(diff.removed_news)}")
    lines.append("")

    if diff.added_repos:
        lines.append("### New Repositories")
        for repo in diff.added_repos[:limit]:
            lines.append(f"- [{repo.full_name}]({repo.url}) · ★ {repo.stars:,}")
        lines.append("")

    if diff.star_changes:
        lines.append("### Star Changes")
        for change in diff.star_changes[:limit]:
            sign = "+" if change.delta >= 0 else ""
            lines.append(
                f"- [{change.repo.full_name}]({change.repo.url}) · "
                f"{change.previous_stars:,} → {change.current_stars:,} ({sign}{change.delta:,})"
            )
        lines.append("")

    if diff.removed_repos:
        lines.append("### Removed Repositories")
        for repo in diff.removed_repos[:limit]:
            lines.append(f"- {repo.full_name}")
        lines.append("")

    if diff.added_news:
        lines.append("### New News")
        for title in diff.added_news[:limit]:
            lines.append(f"- {title}")
        lines.append("")

    return "\n".join(lines).rstrip()
