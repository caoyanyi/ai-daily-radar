from pathlib import Path

from ai_daily_radar.models import NewsItem, RepoItem, RadarReport
from ai_daily_radar.trends import (
    compare_reports,
    latest_snapshot,
    load_snapshot,
    render_trend,
    save_snapshot,
)


def _report(stars: dict[str, int], news_urls: list[str]) -> RadarReport:
    return RadarReport(
        generated_at="2027-01-01T08:00:00+00:00",
        news=[
            NewsItem(title=f"News {url}", url=url, source="Test")
            for url in news_urls
        ],
        repos=[
            RepoItem(full_name=name, url=f"https://github.com/{name}", stars=star)
            for name, star in stars.items()
        ],
    )


def test_compare_reports_detects_added_removed_and_star_changes() -> None:
    previous = _report({"owner/keep": 100, "owner/remove": 50}, ["https://example.com/old"])
    current = _report({"owner/keep": 120, "owner/add": 10}, ["https://example.com/new"])

    diff = compare_reports(current, previous)

    assert [repo.full_name for repo in diff.added_repos] == ["owner/add"]
    assert [repo.full_name for repo in diff.removed_repos] == ["owner/remove"]
    assert diff.star_changes[0].repo.full_name == "owner/keep"
    assert diff.star_changes[0].delta == 20
    assert diff.added_news == ["News https://example.com/new"]
    assert diff.removed_news == ["News https://example.com/old"]


def test_render_trend_contains_sections() -> None:
    diff = compare_reports(_report({"a/b": 110}, []), _report({"a/b": 100}, []))
    markdown = render_trend(diff)

    assert "## Trend Changes" in markdown
    assert "100 → 110 (+10)" in markdown


def test_snapshot_save_load_and_latest(tmp_path: Path) -> None:
    snapshot_dir = tmp_path / "snapshots"
    report = _report({"a/b": 1}, [])
    first = save_snapshot(report, snapshot_dir)
    second = save_snapshot(report, snapshot_dir)

    assert first.exists()
    assert second.exists()
    assert latest_snapshot(snapshot_dir) == second
    loaded = load_snapshot(first)
    assert loaded.repos[0].full_name == "a/b"
