"""Keyword-based topic classification for news and repositories."""

KEYWORD_RULES: dict[str, list[str]] = {
    "Agent": [
        "agent",
        "agents",
        "autonomous",
        "assistant",
        "workflow",
        "mcp",
        "skill",
    ],
    "Coding Tool": [
        "code",
        "coding",
        "developer",
        "cli",
        "repository",
        "refactor",
        "review",
    ],
    "Model": [
        "model",
        "llm",
        "inference",
        "training",
        "transformer",
        "open-weight",
        "local model",
    ],
    "Multimodal": [
        "video",
        "image",
        "audio",
        "speech",
        "robot",
        "3d",
        "multimodal",
    ],
    "Security": [
        "security",
        "privacy",
        "red team",
        "penetration",
        "reverse",
        "vulnerability",
        "leak",
    ],
}


def classify_text(text: str) -> str:
    lowered = text.lower()
    best_category = "General"
    best_hits = 0
    for category, keywords in KEYWORD_RULES.items():
        hits = sum(1 for keyword in keywords if keyword in lowered)
        if hits > best_hits:
            best_category = category
            best_hits = hits
    return best_category


def classify_repo(full_name: str, description: str, topics: list[str]) -> str:
    text = " ".join([full_name, description, " ".join(topics)])
    return classify_text(text)
