from .models import NewsItem, RepoItem, RadarReport, now_iso


def sample_report() -> RadarReport:
    news = [
        NewsItem(
            title="OpenAI prioritizes revenue and efficiency ahead of planned IPO",
            url="https://example.com/openai-revenue-efficiency",
            source="Example News",
            summary="OpenAI leadership told staff that revenue and compute efficiency are now the main business metrics.",
            published_at="2026-12-30T08:00:00Z",
            category="Model",
            score=9.0,
        ),
        NewsItem(
            title="NVIDIA shares startup investments across AI labs and robotics",
            url="https://example.com/nvidia-ai-investments",
            source="Example News",
            summary="The report covers recent Nvidia-backed AI infrastructure, model, and robotics companies.",
            published_at="2026-12-30T07:30:00Z",
            category="Robotics",
            score=8.0,
        ),
    ]
    repos = [
        RepoItem(
            full_name="stablyai/orca",
            url="https://github.com/stablyai/orca",
            description="Orchestrate multiple coding agents in parallel git worktrees across desktop, mobile, and remote runtimes.",
            language="TypeScript",
            stars=221618,
            weekly_stars=18067,
            topics=["ai-agent", "coding-agent"],
            category="Agent",
            score=18.0,
            owner="stablyai",
            last_updated="2026-12-29T12:00:00Z",
        ),
        RepoItem(
            full_name="NVIDIA/NOCA",
            url="https://github.com/NVIDIA/NOCA",
            description="Open Computer Agent for desktop, browser, and terminal workflows on isolated target machines.",
            language="Python",
            stars=14188,
            weekly_stars=7268,
            topics=["agent", "automation"],
            category="Agent",
            score=7.0,
            owner="NVIDIA",
            last_updated="2026-12-29T10:00:00Z",
        ),
        RepoItem(
            full_name="firecrawl/firecrawl",
            url="https://github.com/firecrawl/firecrawl",
            description="Open-source web scraping and crawling API that returns LLM-ready markdown for AI agents.",
            language="TypeScript",
            stars=225230,
            weekly_stars=2355,
            topics=["scraping", "llm"],
            category="Coding Tool",
            score=6.0,
            owner="firecrawl",
            last_updated="2026-12-29T09:00:00Z",
        ),
    ]
    return RadarReport(generated_at=now_iso(), news=news, repos=repos)
