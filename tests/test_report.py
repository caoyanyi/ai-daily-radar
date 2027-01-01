from ai_daily_radar.models import RepoItem, RadarReport
from ai_daily_radar.report import render_markdown
from ai_daily_radar.sample_data import sample_report


def test_render_markdown_contains_sections() -> None:
    markdown = render_markdown(sample_report())
    assert "## AI News" in markdown
    assert "## Trending GitHub AI Repositories" in markdown
    assert "stablyai/orca" in markdown
    assert "本周估算 +18,067" in markdown


def test_render_markdown_includes_trend_when_previous_exists() -> None:
    current = sample_report()
    previous = RadarReport(
        generated_at="2026-12-29T08:00:00+00:00",
        news=current.news,
        repos=[
            RepoItem(
                full_name=repo.full_name,
                url=repo.url,
                stars=repo.stars - 10,
                weekly_stars=repo.weekly_stars,
            )
            for repo in current.repos
        ],
    )

    markdown = render_markdown(current, previous)

    assert "## Trend Changes" in markdown
    assert "Star Changes" in markdown
