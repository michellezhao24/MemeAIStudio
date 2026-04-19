"""Simple PNG when Gemini image generation is unavailable."""

from __future__ import annotations

import io
from typing import Any

from PIL import Image, ImageDraw, ImageFont


def placeholder_png(title: str, subtitle: str = "") -> bytes:
    img = Image.new("RGB", (900, 900), (248, 250, 252))
    draw = ImageDraw.Draw(img)
    font: Any
    small: Any
    try:
        font = ImageFont.truetype("Helvetica", 28)
        small = ImageFont.truetype("Helvetica", 20)
    except OSError:
        font = small = ImageFont.load_default()
    draw.text((40, 60), title[:80], fill=(30, 41, 59), font=font)
    if subtitle:
        draw.text((40, 120), subtitle[:120], fill=(71, 85, 105), font=small)
    draw.rectangle([20, 20, 880, 880], outline=(203, 213, 225), width=3)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
