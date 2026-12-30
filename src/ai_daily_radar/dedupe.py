"""Normalization and deduplication helpers."""

from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "ref",
    "fbclid",
}


def normalize_url(url: str) -> str:
    parsed = urlparse(url.strip())
    query = [
        (key, value)
        for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if key not in TRACKING_PARAMS
    ]
    cleaned = parsed._replace(
        scheme=parsed.scheme.lower(),
        netloc=parsed.netloc.lower(),
        path=parsed.path.rstrip("/"),
        query=urlencode(query),
        fragment="",
    )
    return urlunparse(cleaned)


def title_key(title: str) -> str:
    return "".join(char.lower() for char in title if char.isalnum())


def is_duplicate(
    item_url: str,
    item_title: str,
    seen_urls: set[str],
    seen_titles: set[str],
) -> bool:
    normalized_url = normalize_url(item_url)
    normalized_title = title_key(item_title)
    return normalized_url in seen_urls or normalized_title in seen_titles


def mark_seen(
    item_url: str,
    item_title: str,
    seen_urls: set[str],
    seen_titles: set[str],
) -> None:
    seen_urls.add(normalize_url(item_url))
    seen_titles.add(title_key(item_title))
