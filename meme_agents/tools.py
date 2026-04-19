"""
Named studio tools (camelCase) used by Meme AI Studio.

These names match public/prompt_chat.txt and the product contract:
buildUserProfile, planSocialContext, extractTrendContext,
generateCartoonPack, generateAnchorPack, generateEmojiVideo,
translateCopywriting.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from meme_agents import gemini_service, project_manager

logger = logging.getLogger(__name__)


def buildUserProfile(project_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    """Merge fields into user_profile.json (personality, audience, vibe, etc.)."""
    project_manager.ensure_project(project_id)
    path = project_manager.project_path(project_id) / "user_profile.json"
    return project_manager.merge_json_file(path, updates)


def planSocialContext(project_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    """Merge pipeline / platform / use-case fields into context_plan.json."""
    project_manager.ensure_project(project_id)
    path = project_manager.project_path(project_id) / "context_plan.json"
    return project_manager.merge_json_file(path, updates)


def extractTrendContext(
    project_id: str,
    *,
    platform: str,
    audience: str = "",
    meme_type: str = "meme / short-form social",
    social_context: str = "",
    search_terms: list[str] | None = None,
) -> dict[str, Any]:
    """
    Web-search-based meme trend extraction (Gemini + Google Search).
    Writes trend_context.json. Use for trend-aware generation only.
    Ignores broad unrelated news; focuses on meme formats, captions, reactions, tropes.
    """
    project_manager.ensure_project(project_id)
    terms = list(search_terms or [])
    for extra in (platform, audience, social_context, meme_type):
        if isinstance(extra, str) and extra.strip() and extra not in terms:
            terms.append(extra.strip())
    ctx_line = social_context or audience or "general social"
    data = gemini_service.extract_trends_web(
        platform=platform or "general",
        audience=audience or ctx_line,
        meme_type=meme_type,
        search_terms=terms[:12],
    )
    if isinstance(data, dict):
        data["extraction_tool"] = "extractTrendContext"
        data["focus"] = (
            "meme-relevant trends only: viral caption styles, joke formats, "
            "reaction templates, visual tropes, platform-native tone — not general news"
        )
    path = project_manager.project_path(project_id) / "trend_context.json"
    project_manager.write_json(path, data)
    logger.info("extractTrendContext wrote trend_context.json for %s", project_id)
    return data if isinstance(data, dict) else {}


def writeSkippedTrendContext(
    project_id: str, reason: str = "user skipped"
) -> dict[str, Any]:
    project_manager.ensure_project(project_id)
    data = gemini_service.skip_trends()
    data["relevance_explanation"] = reason
    path = project_manager.project_path(project_id) / "trend_context.json"
    project_manager.write_json(path, data)
    return data


def listProjectImageAssets(project_id: str) -> dict[str, list[str]]:
    """Relative paths under the project for UI pickers (runtime-generated files only)."""
    base = project_manager.ensure_project(project_id)
    exts = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
    out: dict[str, list[str]] = {
        "cartoon_outputs": [],
        "anchor_outputs": [],
        "video_assets_uploads": [],
    }

    d = base / "cartoon_outputs"
    if d.is_dir():
        for p in sorted(d.iterdir()):
            if p.is_file() and p.suffix.lower() in exts:
                out["cartoon_outputs"].append(f"cartoon_outputs/{p.name}")

    d = base / "anchor_outputs"
    if d.is_dir():
        for p in sorted(d.iterdir()):
            if p.is_file() and p.suffix.lower() in exts:
                out["anchor_outputs"].append(f"anchor_outputs/{p.name}")

    up = base / "video_assets" / "uploads"
    if up.is_dir():
        for p in sorted(up.iterdir()):
            if p.is_file() and p.suffix.lower() in exts:
                out["video_assets_uploads"].append(f"video_assets/uploads/{p.name}")

    return out


def translateCopywriting(
    original_text: str,
    target_language: str,
    *,
    platform: str = "",
    vibe: str = "",
    visual_style_hint: str = "",
    humor_style: str = "",
    project_id: str | None = None,
) -> dict[str, Any]:
    """
    Localization-first caption / copy translation (Gemini).
    Optionally records the last result on context_plan.json for the session.
    """
    from meme_agents.translation import translate_meme_copywriting

    translated = translate_meme_copywriting(
        original_text,
        target_language,
        platform=platform,
        vibe=vibe,
        visual_style_hint=visual_style_hint,
        humor_style=humor_style,
    ).strip()
    payload: dict[str, Any] = {
        "translated_text": translated,
        "tool": "translateCopywriting",
    }
    if project_id:
        project_manager.ensure_project(project_id)
        planSocialContext(
            project_id,
            {
                "last_copywriting_translation": {
                    "source_text": original_text,
                    "target_language": target_language,
                    "platform": platform,
                    "vibe": vibe,
                    "translated_text": translated,
                }
            },
        )
    return payload
