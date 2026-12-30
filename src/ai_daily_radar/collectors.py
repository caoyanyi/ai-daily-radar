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
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def _headers() -> dict[str, str]:
    token = os.getenv("GITHUB_TOKEN", "").strip()
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _search_query(config: RadarConfig) -> str:
    topic_query = " ".join(f"topic:{topic}" for topic in config.github_topics)
    return f"{topic_query} stars:>{config.min_stars}".strip()


def collect_github_repos(config: RadarConfig) -> list[RepoItem]:
    params = {
        "q": _search_query(config),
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
        stars = int(item.get("stargazers_count", 0))
        created_at = item.get("created_at", "")
        weekly_stars = _estimate_weekly_stars(stars, created_at)
        repos.append(
            RepoItem(
                full_name=full_name,
                url=item.get("html_url", ""),
                description=description,
                language=item.get("language") or "",
                stars=stars,
                weekly_stars=weekly_stars,
                topics=topics,
                category=classify_repo(full_name, description, topics),
                score=float(weekly_stars if weekly_stars is not None else stars),
                owner=item.get("owner", {}).get("login", ""),
                last_updated=item.get("updated_at", ""),
            )
        )
    repos.sort(key=lambda repo: repo.score, reverse=True)
    return repos


def _estimate_weekly_stars(stars: int, created_at: str) -> int | None:
    """Fallback weekly-star estimate.

    GitHub Search does not expose 7-day star delta. This MVP stores total stars
    and computes a conservative daily average from repository age as a proxy.
    Third-party trackers can replace this estimate with measured weekly deltas.
    """
    if not created_at:
        return None
    try:
        created_year, created_month, created_day = (int(part) for part in created_at[:10].split("-"))
    except ValueError:
        return None
    age_days = max(1, (_today_index(created_year, created_month, created_day)))
    daily_average = stars / age_days
    return max(0, round(daily_average * 7))


def _today_index(year: int, month: int, day: int) -> int:
    from datetime import date

    return (date.today() - date(year, month, day)).days


def _entry_title(entry: ET.Element) -> str:
    return (entry.findtext("title") or entry.findtext("atom:title", namespaces=ATOM_NS) or "").strip()


def _entry_link(entry: ET.Element) -> str:
    link = entry.findtext("link")
    if link:
        return link.strip()
    atom_link = entry.find("atom:link", ATOM_NS)
    if atom_link is not None:
        return (atom_link.attrib.get("href") or "").strip()
    return ""


def _entry_summary(entry: ET.Element) -> str:
    return (
        entry.findtext("description")
        or entry.findtext("summary")
        or entry.findtext("atom:summary", namespaces=ATOM_NS)
        or ""
    ).strip()


def _entry_published(entry: ET.Element) -> str:
    return (
        entry.findtext("pubDate")
        or entry.findtext("published")
        or entry.findtext("atom:published", namespaces=ATOM_NS)
        or ""
    ).strip()


def collect_rss_news(config: RadarConfig) -> list[NewsItem]:
    news: list[NewsItem] = []
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()

    for source in config.news_sources:
        url = source.get("url", "")
        name = source.get("name", url)
        if not url:
            continue
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            root = ET.fromstring(response.content)
        except (requests.RequestException, ET.ParseError):
            continue

        entries = root.findall(".//item")
        entries.extend(root.findall(".//atom:entry", ATOM_NS))

        for entry in entries[: config.news_limit]:
            title = _entry_title(entry)
            link = _entry_link(entry)
            summary = _entry_summary(entry)
            published_at = _entry_published(entry)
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
