from ai_daily_radar.classify import classify_repo, classify_text


def test_classify_agent_text() -> None:
    assert classify_text("An autonomous coding agent for terminal workflows") == "Agent"


def test_classify_repo_topics() -> None:
    category = classify_repo("owner/example", "LLM inference engine", ["llm", "inference"])
    assert category == "Model"


def test_classify_security_text() -> None:
    assert classify_text("Red team penetration testing agent") == "Security"
