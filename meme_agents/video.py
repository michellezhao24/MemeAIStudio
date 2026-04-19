"""Assemble vertical short-form video with ffmpeg (cuts + slight zoom)."""

from __future__ import annotations

import logging
import shutil
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def gif_first_frame_to_png(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src),
            "-vframes",
            "1",
            str(dest),
        ],
        check=True,
        capture_output=True,
    )


def build_vertical_meme_video(
    image_paths: list[Path],
    out_path: Path,
    *,
    total_duration: float = 12.0,
    size: tuple[int, int] = (1080, 1920),
) -> None:
    """Low-motion vertical video: one subtle zoom segment per image."""
    if not image_paths:
        raise ValueError("No frames")
    if not ffmpeg_available():
        raise RuntimeError("ffmpeg not found in PATH")

    w, h = size
    n = len(image_paths)
    seg_dur = total_duration / n
    fps = 24
    frames = max(2, int(round(seg_dur * fps)))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    seg_files: list[Path] = []
    work = out_path.parent

    for i, img in enumerate(image_paths):
        segf = work / f"_seg_{i:02d}.mp4"
        zoom = "min(zoom+0.0010,1.06)"
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
            f"zoompan=z='{zoom}':d={frames}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={w}x{h}:fps={fps}"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            str(img),
            "-vf",
            vf,
            "-t",
            str(seg_dur),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(segf),
        ]
        logger.info("Running ffmpeg segment: %s", " ".join(cmd))
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr or proc.stdout or "ffmpeg segment failed")
        seg_files.append(segf)

    concat_list = work / "_concat.txt"
    lines = [f"file '{p.resolve()}'" for p in seg_files]
    concat_list.write_text("\n".join(lines), encoding="utf-8")
    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(out_path),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr or proc.stdout or "ffmpeg concat failed")
