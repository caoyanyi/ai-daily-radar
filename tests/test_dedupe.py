from ai_daily_radar.dedupe import is_duplicate, mark_seen, normalize_url


def test_normalize_url_removes_tracking_params() -> None:
    url = "https://Example.com/Post/?utm_source=news&id=123#section"
    assert normalize_url(url) == "https://example.com/Post?id=123"


def test_dedupe_by_url_and_title() -> None:
    urls: set[str] = set()
    titles: set[str] = set()
    assert not is_duplicate("https://example.com/a?utm_source=x", "Hello World", urls, titles)
    mark_seen("https://example.com/a?utm_source=x", "Hello World", urls, titles)
    assert is_duplicate("https://example.com/a", "hello-world", urls, titles)
