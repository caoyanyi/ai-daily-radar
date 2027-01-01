from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any


@dataclass
class NewsItem:
    title: str
    url: str
    source: str
    summary: str = ""
    published_at: str = ""
    category: str = "General"
    score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RepoItem:
    full_name: str
    url: str
    description: str = ""
    language: str = ""
    stars: int = 0
    weekly_stars: int | None = None
    topics: list[str] = field(default_factory=list)
    category: str = "AI"
    score: float = 0.0
    owner: str = ""
    last_updated: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RadarReport:
    generated_at: str
    news: list[NewsItem]
    repos: list[RepoItem]

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "news": [item.to_dict() for item in self.news],
            "repos": [item.to_dict() for item in self.repos],
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "RadarReport":
        return cls(
            generated_at=str(raw.get("generated_at", "")),
            news=[NewsItem(**item) for item in raw.get("news", [])],
            repos=[RepoItem(**item) for item in raw.get("repos", [])],
        )


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
