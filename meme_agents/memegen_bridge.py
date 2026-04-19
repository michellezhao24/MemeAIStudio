"""Build memegen custom-template URLs and fetch rendered memes."""

from __future__ import annotations

import aiohttp
from sanic.request import Request

from app.models import Template
from meme_agents import project_manager


def public_asset_url(request: Request, project_id: str, relative_path: str) -> str:
    return request.app.url_for(
        "Studio.serve_file",
        project_id=project_id,
        path=relative_path,
        _external=True,
        _scheme=request.scheme,
    )


def build_custom_meme_url(
    request: Request,
    project_id: str,
    relative_background: str,
    text_lines: list[str],
    *,
    extension: str = "png",
) -> str:
    bg = public_asset_url(request, project_id, relative_background)
    template = Template("_custom")
    return template.build_custom_url(
        request,
        text_lines,
        background=bg,
        extension=extension,
    )


async def download_url_to_bytes(url: str) -> bytes:
    async with aiohttp.ClientSession(
        timeout=aiohttp.ClientTimeout(total=60),
        headers={"User-Agent": "meme-ai-studio/1.0"},
    ) as session:
        async with session.get(url) as resp:
            if resp.status != 200:
                raise RuntimeError(f"HTTP {resp.status} fetching {url}")
            return await resp.read()


async def save_meme_from_url(
    request: Request,
    project_id: str,
    relative_background: str,
    text_lines: list[str],
    dest_relative: str,
) -> str:
    url = build_custom_meme_url(request, project_id, relative_background, text_lines)
    data = await download_url_to_bytes(url)
    base = project_manager.project_path(project_id)
    dest = project_manager.safe_public_path(base, *dest_relative.split("/"))
    if dest is None:
        raise ValueError("Invalid destination path")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return dest_relative
