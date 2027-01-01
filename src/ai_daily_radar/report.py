import json
from pathlib import Path

from .models import RadarReport
from .trends import TrendDiff, compare_reports, render_trend


def write_report(
    report: RadarReport,
    output_dir: str,
    previous: RadarReport | None = None,
) -> tuple[Path, Path]:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "report.json"
    json_path.write_text(
        json.dumps(report.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    md_path = out_dir / "report.md"
    md_path.write_text(render_markdown(report, previous), encoding="utf-8")
    return json_path, md_path


def render_markdown(report: RadarReport, previous: RadarReport | None = None) -> str:
    lines = ["# AI Daily Radar", "", f"Generated at: {report.generated_at}", ""]

    lines.append("## AI News")
    lines.append("")
    if not report.news:
        lines.append("No news items collected.")
    for index, item in enumerate(report.news, start=1):
        lines.append(f"{index}. **[{item.title}]({item.url})** — {item.source} · {item.category}")
        if item.summary:
            lines.append(f"   {item.summary}")
    lines.append("")

    lines.append("## Trending GitHub AI Repositories")
    lines.append("")
    if not report.repos:
        lines.append("No repositories collected.")
    for index, repo in enumerate(report.repos, start=1):
        topics = ", ".join(repo.topics) if repo.topics else "—"
        weekly = f" · 本周估算 +{repo.weekly_stars:,}" if repo.weekly_stars is not None else ""
        lines.append(
            f"{index}. **[{repo.full_name}]({repo.url})** — {repo.category} · ★ {repo.stars:,}{weekly} · {repo.language or 'Unknown'}"
        )
        if repo.description:
            lines.append(f"   {repo.description}")
        lines.append(f"   Topics: {topics}")
    lines.append("")

    if previous is not None:
        diff = compare_reports(report, previous)
        lines.extend(render_trend(diff).splitlines())
        lines.append("")

    lines.append("## Notes")
    lines.append("")
    lines.append("- Repository stars are collected from the GitHub Search API; weekly stars are an age-based estimate until a measured tracker source is configured.")
    lines.append("- News deduplication uses normalized URLs and normalized titles.")
    return "\n".join(lines)
