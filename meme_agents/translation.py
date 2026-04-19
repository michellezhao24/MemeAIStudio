"""Copywriting translation: preserve humor, meme energy, and platform vibe (Gemini)."""

from __future__ import annotations

import logging

from meme_agents import gemini_service

logger = logging.getLogger(__name__)

TRANSLATION_AGENT_SYSTEM = """Role: You are a Multi-lingual Creative Strategist specializing in global internet culture and Gen-Z slang.

Task: Translate the provided "Source Text" into the "Target Language" while maintaining the original humor, sarcasm, or "meme energy."

Guidelines:
- Localization over translation: Do not translate word-for-word. If the source uses a local meme, replace it with an equivalent meme or slang in the target language that lands the same joke.
- Platform aesthetics: Adjust tone and formatting for the specific platform (e.g., emojis and warm, scroll-stopping phrasing for Xiaohongshu/RED; concise, sharp wit for X/Twitter; polished hooks for Instagram; chaotic energy where appropriate for TikTok or group chat).
- Consistency: Match the emotional register implied by the "Desired Vibe" and any visual / plan style hint so the line would sit naturally next to the meme visuals described in cartoon_plan or anchor_plan workflows.

Output rules:
- Return ONLY the translated line(s) of copy. No preamble, no markdown fences, no meta commentary unless the user explicitly asked for it in the source."""


def translate_meme_copywriting(
    original_text: str,
    target_language: str,
    *,
    platform: str = "",
    vibe: str = "",
    visual_style_hint: str = "",
    humor_style: str = "",
) -> str:
    """
    Copywriting translation tool (product name: translateCopywriting).

    Fills the Translation Agent prompt template and calls Gemini text generation.
    """
    original_text = (original_text or "").strip()
    target_language = (target_language or "").strip()
    if not original_text:
        raise ValueError("original_text is required")
    if not target_language:
        raise ValueError("target_language is required")

    user = f"""Context:
Source Text: {original_text}
Target Language: {target_language}
Platform: {platform or "general social"}
Desired Vibe: {vibe or "match the source energy"}
{f"Humor / tone hint: {humor_style}" if humor_style else ""}
{f"Visual / plan style hint (stay consistent with meme look): {visual_style_hint}" if visual_style_hint else ""}

Produce the localized copy now. Remember: localization over literal translation; keep meme energy."""

    logger.info("translateCopywriting: %s → %s", target_language, platform or "?")
    return gemini_service.generate_text(
        TRANSLATION_AGENT_SYSTEM,
        user,
        temperature=0.65,
    )
