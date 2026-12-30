from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from .collectors import collect_github_repos, collect_rss_news
from .config import RadarConfig, default_config_dict, load_config
from .models import RadarReport, now_iso
from .report import write_report
from .sample_data import sample_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ai-radar", description="Generate AI news and GitHub repository reports.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Generate a radar report.")
    run_parser.add_argument("--config", default="radar.yaml", help="Path to YAML config file.")
    run_parser.add_argument("--output-dir", default="./out", help="Directory for report.json and report.md.")
    run_parser.add_argument("--sample", action="store_true", help="Use bundled sample data without network access.")

    config_parser = subparsers.add_parser("config", help="Manage configuration.")
    config_sub = config_parser.add_subparsers(dest="config_command", required=True)
    init_parser = config_sub.add_parser("init", help="Write a sample config file.")
    init_parser.add_argument("--output", default="radar.yaml", help="Config output path.")
    return parser


def _run(config_path: str, output_dir: str, use_sample: bool) -> RadarReport:
    if use_sample:
        return sample_report()

    config = load_config(config_path)
    config.output_dir = output_dir
    news = collect_rss_news(config)
    repos = collect_github_repos(config)
    return RadarReport(generated_at=now_iso(), news=news, repos=repos)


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
        report = _run(args.config, args.output_dir, args.sample)
        json_path, md_path = write_report(report, args.output_dir)
        print(f"Report JSON: {json_path}")
        print(f"Report Markdown: {md_path}")
        return 0

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
