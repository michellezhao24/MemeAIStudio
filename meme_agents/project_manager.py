"""Per-run project folders under projects/project_<timestamp>/."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from app import settings

PROJECT_ID_PATTERN = re.compile(r"^project_[0-9]{8}_[0-9]{6}$")


def projects_root() -> Path:
    settings.PROJECTS_DIRECTORY.mkdir(parents=True, exist_ok=True)
    return settings.PROJECTS_DIRECTORY


def new_project_id() -> str:
    return datetime.now().strftime("project_%Y%m%d_%H%M%S")


def validate_project_id(project_id: str) -> bool:
    return bool(PROJECT_ID_PATTERN.match(project_id))


def project_path(project_id: str) -> Path:
    if not validate_project_id(project_id):
        raise ValueError("Invalid project id")
    return projects_root() / project_id


def ensure_project(project_id: str) -> Path:
    base = project_path(project_id)
    if not base.exists():
        raise FileNotFoundError(project_id)
    return base


def create_project() -> str:
    pid = new_project_id()
    base = projects_root() / pid
    base.mkdir(parents=False)
    (base / "cartoon_outputs").mkdir()
    (base / "anchor_outputs").mkdir()
    (base / "anchor_outputs" / "upload").mkdir(parents=True)
    (base / "video_assets").mkdir()
    (base / "video_assets" / "uploads").mkdir(parents=True)

    write_json(
        base / "user_profile.json",
        {
            "personality": "",
            "mbti": "",
            "hobbies": [],
            "communities": [],
            "occupation": "",
            "fandoms": [],
            "vibe": "",
            "audience": "",
            "social_group": "",
        },
    )
    write_json(
        base / "context_plan.json",
        {
            "selected_tab": "",
            "target_platform": "",
            "audience": "",
            "humor_style": "",
            "visual_style": "",
            "meme_type": "",
            "use_case": "",
            "adaptation_strategy": "",
        },
    )
    write_json(
        base / "trend_context.json",
        {
            "trend_extraction_requested": False,
            "skipped": True,
            "platforms_searched": [],
            "search_terms_used": [],
            "extracted_trends": [],
            "caption_styles": [],
            "joke_formats": [],
            "visual_tropes": [],
            "relevance_explanation": "",
            "notes": "Initial stub; run trend extraction or mark skipped.",
        },
    )
    return pid


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_json_dict(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = read_json(path)
    return data if isinstance(data, dict) else {}


def merge_json_file(path: Path, updates: dict[str, Any]) -> dict[str, Any]:
    current: dict[str, Any] = {}
    if path.exists():
        current = read_json(path)
        if not isinstance(current, dict):
            current = {}
    current.update(updates)
    write_json(path, current)
    return current


def safe_public_path(base: Path, *parts: str) -> Path | None:
    """Resolve a path under base; reject traversal."""
    target = (base.joinpath(*parts)).resolve()
    root = base.resolve()
    if not str(target).startswith(str(root)):
        return None
    return target
