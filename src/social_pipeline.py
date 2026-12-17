"""Reference logic for the social content pipeline example."""

from __future__ import annotations

PLATFORMS = {
    "instagram": {"max_chars": 2200, "media": ["image", "carousel", "reel", "story"]},
    "facebook": {"max_chars": 63206, "media": ["image", "video", "reel", "link"]},
    "threads": {"max_chars": 500, "media": ["image", "video", "link"]},
    "whatsapp": {"max_chars": 4096, "media": ["image", "video", "document"]},
    "messenger": {"max_chars": 2000, "media": ["image", "video", "file"]},
    "tiktok": {"max_chars": 2200, "media": ["video", "photo"]},
    "youtube": {"max_chars": 5000, "media": ["video", "short"]},
    "linkedin": {"max_chars": 3000, "media": ["image", "document", "video"]},
    "x": {"max_chars": 280, "media": ["image", "video", "poll"]},
    "pinterest": {"max_chars": 500, "media": ["image", "video"]},
    "reddit": {"max_chars": 40000, "media": ["image", "video", "link"]},
    "telegram": {"max_chars": 4096, "media": ["image", "video", "poll"]},
    "discord": {"max_chars": 2000, "media": ["image", "video", "embed"]},
    "slack": {"max_chars": 40000, "media": ["image", "video", "file"]},
    "bluesky": {"max_chars": 300, "media": ["image", "video"]},
    "mastodon": {"max_chars": 500, "media": ["image", "video", "poll"]},
    "twitch": {"max_chars": 500, "media": ["clip", "announcement"]},
    "snapchat": {"max_chars": 250, "media": ["story", "spotlight"]},
}

LLM_PROVIDERS = {"openai", "anthropic", "gemini", "ollama"}
LLM_PROFILES = {"fast", "balanced", "quality", "local"}


def score_idea(relevance: int, timeliness: int, audience_fit: int, effort: int) -> int:
    """Score an idea from 0 to 100; production effort lowers the score."""
    for value in (relevance, timeliness, audience_fit, effort):
        if not 0 <= value <= 10:
            raise ValueError("scores must be between 0 and 10")
    return relevance * 3 + timeliness * 2 + audience_fit * 3 + (10 - effort) * 2


def validate_llm_choice(provider: str, profile: str) -> dict[str, str]:
    provider = provider.lower()
    profile = profile.lower()
    if provider not in LLM_PROVIDERS:
        raise ValueError(f"unsupported LLM provider: {provider}")
    if profile not in LLM_PROFILES:
        raise ValueError(f"unsupported LLM profile: {profile}")
    if provider == "ollama" and profile != "local":
        raise ValueError("Ollama uses the local profile")
    return {"provider": provider, "profile": profile}


def create_publish_jobs(campaign_id: str, platforms: list[str], variant_version: int) -> list[dict]:
    jobs = []
    for platform in platforms:
        key = platform.lower()
        if key not in PLATFORMS:
            raise ValueError(f"unsupported platform: {platform}")
        jobs.append(
            {
                "campaign_id": campaign_id,
                "platform": key,
                "variant_version": variant_version,
                "idempotency_key": f"{campaign_id}:{key}:v{variant_version}",
                "max_chars": PLATFORMS[key]["max_chars"],
                "status": "awaiting_approval",
            }
        )
    return jobs


def apply_approval(job: dict, action: str) -> dict:
    transitions = {
        "approve": "approved",
        "reject": "rejected",
        "edit": "edit_requested",
        "regenerate": "generating",
        "schedule": "scheduled",
    }
    if action not in transitions:
        raise ValueError(f"unsupported approval action: {action}")
    return {**job, "status": transitions[action]}
