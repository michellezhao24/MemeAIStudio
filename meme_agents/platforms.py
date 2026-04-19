"""Platform-specific adaptation hints for captions, pacing, and tone."""

from __future__ import annotations

from typing import Any

# Keys are normalized lowercase; user input is matched loosely.
ADAPTATIONS: dict[str, dict[str, Any]] = {
    "tiktok": {
        "pacing": "fast",
        "caption_density": "high",
        "tone": "bold, trend-aware, punchy",
        "visual_polish": "high contrast, sticker-like captions OK",
        "meme_reusability": "medium",
        "trend_sensitivity": "high",
    },
    "instagram": {
        "pacing": "medium",
        "caption_density": "medium",
        "tone": "clean, aesthetic, friendly",
        "visual_polish": "polished, balanced margins",
        "meme_reusability": "high",
        "trend_sensitivity": "medium",
    },
    "group chat": {
        "pacing": "fast",
        "caption_density": "low",
        "tone": "direct, emotional, reaction-first",
        "visual_polish": "low — readability over polish",
        "meme_reusability": "very high",
        "trend_sensitivity": "low",
    },
    "xiaohongshu": {
        "pacing": "medium",
        "caption_density": "medium-high",
        "tone": "warm, lifestyle, aesthetic",
        "visual_polish": "high",
        "meme_reusability": "medium",
        "trend_sensitivity": "medium-high",
    },
    "red": {
        "pacing": "medium",
        "caption_density": "medium-high",
        "tone": "warm, lifestyle, aesthetic",
        "visual_polish": "high",
        "meme_reusability": "medium",
        "trend_sensitivity": "medium-high",
    },
    "wechat": {
        "pacing": "medium",
        "caption_density": "medium",
        "tone": "friendly, shareable in private circles",
        "visual_polish": "medium",
        "meme_reusability": "high",
        "trend_sensitivity": "low-medium",
    },
    "x": {
        "pacing": "fast",
        "caption_density": "medium",
        "tone": "witty, concise",
        "visual_polish": "medium",
        "meme_reusability": "high",
        "trend_sensitivity": "high",
    },
    "twitter": {
        "pacing": "fast",
        "caption_density": "medium",
        "tone": "witty, concise",
        "visual_polish": "medium",
        "meme_reusability": "high",
        "trend_sensitivity": "high",
    },
    "discord": {
        "pacing": "fast",
        "caption_density": "low-medium",
        "tone": "casual, community in-jokes OK",
        "visual_polish": "low",
        "meme_reusability": "very high",
        "trend_sensitivity": "medium",
    },
    "whatsapp": {
        "pacing": "fast",
        "caption_density": "low",
        "tone": "personal, direct",
        "visual_polish": "low",
        "meme_reusability": "high",
        "trend_sensitivity": "low",
    },
    "telegram": {
        "pacing": "fast",
        "caption_density": "low-medium",
        "tone": "casual, sticker culture friendly",
        "visual_polish": "low-medium",
        "meme_reusability": "high",
        "trend_sensitivity": "medium",
    },
    "youtube shorts": {
        "pacing": "fast",
        "caption_density": "high",
        "tone": "hook-first, bold",
        "visual_polish": "high",
        "meme_reusability": "medium",
        "trend_sensitivity": "high",
    },
}


def normalize_platform(name: str) -> str:
    n = name.strip().lower()
    for prefix, key in (
        ("youtube", "youtube shorts"),
        ("tiktok", "tiktok"),
        ("instagram", "instagram"),
        ("group", "group chat"),
        ("微信", "wechat"),
        ("小红书", "xiaohongshu"),
        ("discord", "discord"),
    ):
        if prefix in n:
            return key
    if "shorts" in n:
        return "youtube shorts"
    return n


def adaptation_for(platform: str) -> dict[str, Any]:
    key = normalize_platform(platform)
    for candidate in (key, key.replace(" ", "")):
        if candidate in ADAPTATIONS:
            return dict(ADAPTATIONS[candidate])
    return {
        "pacing": "medium",
        "caption_density": "medium",
        "tone": "balanced for the stated platform",
        "visual_polish": "medium",
        "meme_reusability": "medium",
        "trend_sensitivity": "medium",
        "note": "Generic adaptation — user-specified platform",
    }
