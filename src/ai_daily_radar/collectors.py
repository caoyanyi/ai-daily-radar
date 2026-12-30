"""Network collectors for GitHub repositories and RSS news sources."""

from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from typing import Any

import requests

from .classify import classify_repo, classify_text
from .config import RadarConfig
from .dedupe import is_duplicate, mark_seen
from .models import NewsItem, RepoItem

GITHUB_API = "https://api.github.com/search/repositories"
REQUEST_TIMEOUT = 15


def _headers() -> dict[str, str]:
    token = os.getenv("GITHUB_TOKEN", "").strip()
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def collect_github_repos(config: RadarConfig) -> list[RepoItem]:
    query = " ".join(f"topic:{topic}" for topic in config.github_topics)
    query = f"{query} stars:>{config.min_stars}".strip()
    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": min(config.repo_limit, 30),
    }
    response = requests.get(
        GITHUB_API,
        params=params,
        headers=_headers(),
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    payload: dict[str, Any] = response.json()

    repos: list[RepoItem] = []
    for item in payload.get("items", [])[: config.repo_limit]:
        topics = item.get("topics", [])
        description = item.get("description") or ""
        full_name = item.get("full_name", "")
        repos.append(
            RepoItem(
                full_name=full_name,
                url=item.get("html_url", ""),
                description=description,
                language=item.get("language") or "",
                stars=int(item.get("stargazers_count", 0)),
                topics=topics,
                category=classify_repo(full_name, description, topics),
                score=float(item.get("stargazers_count", 0)),
                owner=item.get("owner", {}).get("login", ""),
                last_updated=item.get("updated_at", ""),
            )
        )
    return repos


def collect_rss_news(config: RadarConfig) -> list[NewsItem]:
    news: list[NewsItem] = []
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()

    for source in config.news_sources:
        url = source.get("url", "")
        name = source.get("name", url)
        if not url:
            continue
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        root = ET.fromstring(response.content)

        for entry in root.findall(".//item")[: config.news_limit]:
            title = (entry.findtext("title") or "").strip()
            link = (entry.findtext("link") or "").strip()
            summary = (entry.findtext("description") or "").strip()
            published_at = (entry.findtext("pubDate") or "").strip()
            if not title or not link:
                continue
            if is_duplicate(link, title, seen_urls, seen_titles):
                continue
            mark_seen(link, title, seen_urls, seen_titles)
            news.append(
                NewsItem(
                    title=title,
                    url=link,
                    source=name,
                    summary=summary,
                    published_at=published_at,
                    category=classify_text(" ".join([title, summary])),
                    score=1.0,
                )
            )
    return news[: config.news_limit]
