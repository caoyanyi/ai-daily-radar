from ai_daily_radar.report import render_markdown
from ai_daily_radar.sample_data import sample_report


def test_render_markdown_contains_sections() -> None:
    markdown = render_markdown(sample_report())
    assert "## AI News" in markdown
    assert "## Trending GitHub AI Repositories" in markdown
    assert "stablyai/orca" in markdown
    assert "本周估算 +18,067" in markdown
