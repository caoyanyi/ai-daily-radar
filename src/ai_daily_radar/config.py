from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class RadarConfig:
    news_limit: int = 10
    repo_limit: int = 20
    news_sources: list[dict[str, str]] = field(default_factory=list)
    github_topics: list[str] = field(default_factory=list)
    min_stars: int = 100
    output_dir: str = "./out"
    snapshot_dir: str = "./.radar-snapshots"

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "RadarConfig":
        news = raw.get("news", {})
        github = raw.get("github", {})
        output = raw.get("output", {})
        return cls(
            news_limit=int(news.get("limit", 10)),
            repo_limit=int(github.get("limit", 20)),
            news_sources=list(news.get("sources", [])),
            github_topics=list(github.get("topics", [])),
            min_stars=int(github.get("min_stars", 100)),
            output_dir=str(output.get("dir", output.get("directory", "./out"))),
            snapshot_dir=str(output.get("snapshot_dir", "./.radar-snapshots")),
        )


def load_config(path: str | Path) -> RadarConfig:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as handle:
        raw = yaml.safe_load(handle) or {}
    return RadarConfig.from_dict(raw)


def default_config_dict() -> dict[str, Any]:
    return {
        "news": {
            "limit": 10,
            "sources": [
                {"name": "Daily AI Thread", "url": "https://www.dailyaithread.com/en/archive"},
            ],
        },
        "github": {
            "limit": 20,
            "topics": ["llm", "ai-agent", "mcp", "local-llm", "machine-learning"],
            "min_stars": 100,
        },
        "output": {"dir": "./out", "snapshot_dir": "./.radar-snapshots"},
    }
