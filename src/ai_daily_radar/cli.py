from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from .collectors import collect_github_repos, collect_rss_news
from .config import RadarConfig, default_config_dict, load_config
from .models import RadarReport, now_iso
from .report import write_report
from .sample_data import sample_report
from .trends import (
    compare_reports,
    latest_snapshot,
    load_snapshot,
    render_trend,
    save_snapshot,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-radar", description="Generate AI news and GitHub repository reports.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Generate a radar report.")
    run_parser.add_argument("--config", default="radar.yaml", help="Path to YAML config file.")
    run_parser.add_argument("--output-dir", default="./out", help="Directory for report.json and report.md.")
    run_parser.add_argument("--snapshot-dir", default=None, help="Directory for historical report snapshots.")
    run_parser.add_argument("--no-snapshot", action="store_true", help="Do not save a historical snapshot.")
    run_parser.add_argument("--sample", action="store_true", help="Use bundled sample data without network access.")

    trend_parser = subparsers.add_parser("trend", help="Compare two report snapshots.")
    trend_parser.add_argument("--current", default="./out/report.json", help="Current report JSON.")
    trend_parser.add_argument("--previous", default=None, help="Previous report JSON.")
    trend_parser.add_argument("--snapshot-dir", default="./.radar-snapshots", help="Snapshot directory used when --previous is omitted.")

    config_parser = subparsers.add_parser("config", help="Manage configuration.")
    config_sub = config_parser.add_subparsers(dest="config_command", required=True)
    init_parser = config_sub.add_parser("init", help="Write a sample config file.")
    init_parser.add_argument("--output", default="radar.yaml", help="Config output path.")
    return parser


def _load_report(args: argparse.Namespace) -> tuple[RadarReport, RadarConfig | None]:
    if args.sample:
        return sample_report(), None

    config = load_config(args.config)
    config.output_dir = args.output_dir
    news = collect_rss_news(config)
    repos = collect_github_repos(config)
    return RadarReport(generated_at=now_iso(), news=news, repos=repos), config


def _run(args: argparse.Namespace) -> int:
    report, config = _load_report(args)
    snapshot_dir = args.snapshot_dir or (config.snapshot_dir if config else "./.radar-snapshots")
    previous: RadarReport | None = None
    snapshot_path: Path | None = None

    if not args.no_snapshot:
        previous_path = latest_snapshot(snapshot_dir)
        if previous_path is not None:
            previous = load_snapshot(previous_path)
        snapshot_path = save_snapshot(report, snapshot_dir)

    json_path, md_path = write_report(report, args.output_dir, previous=previous)
    print(f"Report JSON: {json_path}")
    print(f"Report Markdown: {md_path}")
    if snapshot_path is not None:
        print(f"Snapshot: {snapshot_path}")
    if previous is not None:
        diff = compare_reports(report, previous)
        print(
            "Trend: "
            f"+{len(diff.added_repos)} repos, "
            f"-{len(diff.removed_repos)} repos, "
            f"{len(diff.star_changes)} star changes, "
            f"+{len(diff.added_news)} news"
        )
    return 0


def _trend(args: argparse.Namespace) -> int:
    current = load_snapshot(args.current)
    if args.previous:
        previous = load_snapshot(args.previous)
    else:
        previous_path = latest_snapshot(args.snapshot_dir, exclude=args.current)
        if previous_path is None:
            raise SystemExit("No previous snapshot found. Run `ai-radar run` at least twice or pass --previous.")
        previous = load_snapshot(previous_path)

    print(render_trend(compare_reports(current, previous)))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "config" and args.config_command == "init":
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(yaml.safe_dump(default_config_dict(), allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"Config written to {output}")
        return 0

    if args.command == "run":
        return _run(args)

    if args.command == "trend":
        return _trend(args)

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
