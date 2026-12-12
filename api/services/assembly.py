"""FFmpeg-based assembly engine.

Given an EDL + resolved asset paths + VO / music audio tracks, produce
a final rendered MP4 per aspect ratio.
"""

import asyncio
import json
import shutil
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import structlog

from models.edl import CaptionStyle, EditDecisionList, Shot, ShotSource

log = structlog.get_logger(__name__)

ASPECT_DIMENSIONS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


@lru_cache(maxsize=1)
def _drawtext_available() -> bool:
    """True if this ffmpeg build has drawtext (requires libfreetype)."""
    try:
        r = subprocess.run(
            ["ffmpeg", "-hide_banner", "-filters"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        has = any(line.strip().startswith(("T", "V", "A")) and " drawtext " in line for line in r.stdout.splitlines())
        if not has:
            log.warning("assembly.drawtext_missing", msg="captions and text cards will be skipped")
        return has
    except Exception:
        return False


async def assemble(
    edl: EditDecisionList,
    shot_paths: dict[str, Path],
    vo_path: Path | None = None,
    music_path: Path | None = None,
    output_path: Path | None = None,
) -> Path:
    """Render the EDL to an MP4 at the EDL's aspect ratio.

    shot_paths: shot_id → local file path (from asset_router).
    """

    width, height = ASPECT_DIMENSIONS.get(edl.aspect_ratio, (1080, 1920))
    workdir = Path(tempfile.mkdtemp(prefix="promptcut_render_"))

    normalized_shots: list[Path] = []
    for shot in edl.shots:
        duration = shot.end_s - shot.start_s
        normalized = workdir / f"{shot.shot_id}.mp4"
        if shot.source == ShotSource.text_only:
            await _render_text_card(
                text=shot.source_ref,
                duration_s=duration,
                width=width,
                height=height,
                dest=normalized,
            )
        else:
            src = shot_paths[shot.shot_id]
            await _normalize_clip(
                src=src,
                dest=normalized,
                duration_s=duration,
                width=width,
                height=height,
                caption=shot.caption,
                caption_style=shot.caption_style,
                caption_color=edl.captions_color,
                caption_font=edl.captions_font,
            )
        normalized_shots.append(normalized)

    concat_list = workdir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in normalized_shots),
        encoding="utf-8",
    )

    video_only = workdir / "video_only.mp4"
    await _run_ffmpeg([
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list),
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-r", "30",
        str(video_only),
    ])

    final = output_path or (workdir / f"{edl.edl_id}.mp4")
    audio_inputs: list[str] = []
    audio_filters: list[str] = []

    audio_inputs.extend(["-i", str(video_only)])
    next_index = 1
    filter_parts: list[str] = []

    if music_path and music_path.exists():
        audio_inputs.extend(["-i", str(music_path)])
        filter_parts.append(f"[{next_index}:a]volume=0.25[music]")
        music_idx = next_index
        next_index += 1
    else:
        music_idx = None

    if vo_path and vo_path.exists():
        audio_inputs.extend(["-i", str(vo_path)])
        filter_parts.append(f"[{next_index}:a]volume=1.0[vo]")
        vo_idx = next_index
        next_index += 1
    else:
        vo_idx = None

    audio_out = ""
    if music_idx is not None and vo_idx is not None:
        filter_parts.append("[music][vo]amix=inputs=2:duration=longest:dropout_transition=0[aout]")
        audio_out = "[aout]"
    elif music_idx is not None:
        audio_out = "[music]"
    elif vo_idx is not None:
        audio_out = "[vo]"

    if audio_out:
        filter_complex = ";".join(filter_parts)
        await _run_ffmpeg([
            "-y",
            *audio_inputs,
            "-filter_complex", filter_complex,
            "-map", "0:v",
            "-map", audio_out,
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(final),
        ])
    else:
        shutil.copyfile(video_only, final)

    return final


async def _normalize_clip(
    src: Path,
    dest: Path,
    duration_s: float,
    width: int,
    height: int,
    caption: str | None,
    caption_style: CaptionStyle,
    caption_color: str,
    caption_font: str,
) -> None:
    vf_parts = [
        f"scale={width}:{height}:force_original_aspect_ratio=increase",
        f"crop={width}:{height}",
        "setsar=1",
    ]
    if caption and caption_style != CaptionStyle.none and _drawtext_available():
        vf_parts.append(_caption_filter(caption, caption_style, caption_color, width, height))

    cmd = [
        "-y",
        "-i", str(src),
        "-t", f"{duration_s:.3f}",
        "-vf", ",".join(vf_parts),
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-r", "30",
        "-an",
        str(dest),
    ]
    await _run_ffmpeg(cmd)


async def _render_text_card(
    text: str,
    duration_s: float,
    width: int,
    height: int,
    dest: Path,
) -> None:
    if _drawtext_available():
        safe = text.replace("'", "").replace(":", "\\:")
        drawtext = (
            f"drawtext=text='{safe}':fontcolor=white:fontsize=72:"
            f"x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.0"
        )
        await _run_ffmpeg([
            "-y",
            "-f", "lavfi",
            "-i", f"color=c=black:s={width}x{height}:d={duration_s}",
            "-vf", drawtext,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-r", "30",
            str(dest),
        ])
        return
    # drawtext unavailable — render a plain black card at the right duration.
    await _run_ffmpeg([
        "-y",
        "-f", "lavfi",
        "-i", f"color=c=black:s={width}x{height}:d={duration_s}",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-r", "30",
        str(dest),
    ])


def _caption_filter(text: str, style: CaptionStyle, color: str, width: int, height: int) -> str:
    safe = text.replace("'", "").replace(":", "\\:")
    if style == CaptionStyle.full_screen:
        return (
            f"drawtext=text='{safe}':fontcolor={color}:fontsize=80:"
            f"x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.5:boxborderw=20"
        )
    if style == CaptionStyle.pop_word:
        return (
            f"drawtext=text='{safe}':fontcolor={color}:fontsize=72:"
            f"x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=black@0.4:boxborderw=14"
        )
    if style == CaptionStyle.karaoke:
        return (
            f"drawtext=text='{safe}':fontcolor={color}:fontsize=56:"
            f"x=(w-text_w)/2:y=h-200:box=1:boxcolor=black@0.5:boxborderw=12"
        )
    return (
        f"drawtext=text='{safe}':fontcolor={color}:fontsize=52:"
        f"x=(w-text_w)/2:y=h-180:box=1:boxcolor=black@0.5:boxborderw=10"
    )


async def _run_ffmpeg(args: list[str]) -> None:
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg",
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        tail = stderr.decode(errors="replace")[-2000:]
        raise RuntimeError(f"ffmpeg failed (exit {proc.returncode}):\n{tail}")
