"""Given a Shot from an EDL, fetch/generate the actual asset.

Returns a local file path to the resolved media file.
"""

import asyncio
import hashlib
import os
import tempfile
from pathlib import Path

import httpx

from models.edl import Shot, ShotSource
from services.stock import StockRequest, find_video
from services.still_gen import StillRequest, generate_still
from services.video_gen import VideoShotRequest, generate_with_fallback

CACHE_DIR = Path(tempfile.gettempdir()) / "promptcut_cache"
CACHE_DIR.mkdir(exist_ok=True)


async def resolve_shot(shot: Shot, aspect_ratio: str, user_asset_paths: dict[str, str] | None = None) -> Path:
    """Return a local file path to the shot's media. Downloads if remote.

    user_asset_paths: maps asset_id → local path for user uploads.
    """

    user_asset_paths = user_asset_paths or {}

    if shot.source == ShotSource.user_upload:
        if shot.source_ref not in user_asset_paths:
            raise ValueError(f"User asset {shot.source_ref} not in uploads")
        return Path(user_asset_paths[shot.source_ref])

    duration = shot.end_s - shot.start_s
    cache_key = _cache_key(shot, aspect_ratio)
    cached = CACHE_DIR / cache_key
    if cached.exists():
        return cached

    if shot.source == ShotSource.ai_generated:
        req = VideoShotRequest(
            prompt=shot.source_ref,
            duration_s=max(duration, 3.0),
            aspect_ratio=aspect_ratio,
        )
        result = await generate_with_fallback(req)
        await _download_to(result.url, cached)
        return cached

    if shot.source == ShotSource.stock:
        req = StockRequest(
            query=shot.source_ref,
            orientation=_orientation(aspect_ratio),
            min_duration_s=max(duration, 2),
            max_duration_s=15,
        )
        result = await find_video(req)
        await _download_to(result.url, cached)
        return cached

    if shot.source == ShotSource.text_only:
        # text_only shots are rendered directly by ffmpeg composer, not fetched.
        return Path("__TEXT_ONLY__") / shot.source_ref

    raise ValueError(f"Unknown shot source: {shot.source}")


def _cache_key(shot: Shot, aspect_ratio: str) -> str:
    key_input = f"{shot.source}|{shot.source_ref}|{aspect_ratio}|{shot.end_s - shot.start_s}"
    h = hashlib.sha256(key_input.encode()).hexdigest()[:16]
    ext = ".mp4"
    return f"shot-{h}{ext}"


def _orientation(aspect_ratio: str) -> str:
    if aspect_ratio.startswith("9:16") or aspect_ratio.startswith("4:5"):
        return "portrait"
    if aspect_ratio.startswith("1:1"):
        return "square"
    return "landscape"


async def _download_to(url: str, dest: Path) -> None:
    if url.startswith("file://"):
        import shutil
        shutil.copyfile(url[len("file://"):], dest)
        return

    async with httpx.AsyncClient(timeout=httpx.Timeout(120.0)) as client:
        async with client.stream("GET", url) as response:
            response.raise_for_status()
            with dest.open("wb") as f:
                async for chunk in response.aiter_bytes(chunk_size=65536):
                    f.write(chunk)
