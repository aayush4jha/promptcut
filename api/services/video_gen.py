"""Video shot generation — Gemini Veo (free tier) with Pexels stock fallback.

Quality ladder:
  1. Veo 3 (`veo-3.0-generate-preview`)             — primary, highest quality
  2. Veo 3 Fast (`veo-3.0-fast-generate-preview`)   — fallback, same model family
  3. Pexels stock b-roll                            — last resort when Veo quota is exhausted

We never silently degrade to a lower model without reporting it on the result.
"""

import asyncio
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import httpx
import structlog
from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from services.stock import StockRequest, find_video

log = structlog.get_logger(__name__)

VideoProvider = Literal["gemini_veo3", "gemini_veo3_fast", "pexels_stock"]


@dataclass
class VideoShotRequest:
    prompt: str
    duration_s: float
    aspect_ratio: str
    seed: int | None = None


@dataclass
class VideoShotResult:
    url: str
    provider: VideoProvider
    duration_s: float
    cost_inr_estimate: float


def _client() -> genai.Client:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    return genai.Client(api_key=settings.gemini_api_key)


def _clamp_duration(duration_s: float) -> int:
    """Veo supports 4–8 seconds per clip. Clamp and round."""
    return max(4, min(8, int(round(duration_s))))


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=3, max=20))
async def generate_video_shot(
    req: VideoShotRequest,
    provider: VideoProvider = "gemini_veo3",
) -> VideoShotResult:
    """Generate one video shot. Blocks until job completes or raises."""

    if provider == "gemini_veo3":
        return await _generate_via_veo(req, settings.video_model_primary, provider)
    if provider == "gemini_veo3_fast":
        return await _generate_via_veo(req, settings.video_model_fallback, provider)
    if provider == "pexels_stock":
        return await _generate_via_pexels(req)
    raise ValueError(f"Unknown video provider: {provider}")


async def _generate_via_veo(
    req: VideoShotRequest, model: str, tag: VideoProvider
) -> VideoShotResult:
    """Call Veo via the google-genai SDK. Runs the long-poll in a thread
    since the SDK is sync."""

    def _run() -> str:
        client = _client()
        config = types.GenerateVideosConfig(
            aspect_ratio=req.aspect_ratio,
            duration_seconds=_clamp_duration(req.duration_s),
        )
        operation = client.models.generate_videos(
            model=model,
            prompt=req.prompt,
            config=config,
        )
        deadline = time.time() + settings.render_timeout_s
        while not operation.done:
            if time.time() > deadline:
                raise TimeoutError(f"Veo generation timed out ({model})")
            time.sleep(8)
            operation = client.operations.get(operation)

        if operation.error:
            raise RuntimeError(f"Veo error ({model}): {operation.error}")

        videos = operation.response.generated_videos or []
        if not videos:
            raise RuntimeError(f"Veo returned no videos ({model})")

        video_file = videos[0].video
        tmp = Path(tempfile.gettempdir()) / f"veo-{int(time.time()*1000)}.mp4"
        client.files.download(file=video_file)
        video_file.save(str(tmp))
        return str(tmp)

    log.info("video_gen.veo.start", model=model, prompt=req.prompt[:80])
    local_path = await asyncio.to_thread(_run)
    log.info("video_gen.veo.done", model=model, path=local_path)

    return VideoShotResult(
        url=f"file://{local_path}",
        provider=tag,
        duration_s=req.duration_s,
        cost_inr_estimate=0.0,
    )


async def _generate_via_pexels(req: VideoShotRequest) -> VideoShotResult:
    """Pexels stock b-roll fallback when Veo quota is exhausted."""
    orientation = (
        "portrait" if req.aspect_ratio.startswith(("9:", "4:")) else
        "square" if req.aspect_ratio.startswith("1:") else "landscape"
    )
    stock_req = StockRequest(
        query=req.prompt,
        orientation=orientation,
        min_duration_s=max(req.duration_s - 1, 2),
        max_duration_s=req.duration_s + 10,
    )
    result = await find_video(stock_req)
    log.info("video_gen.pexels", query=req.prompt[:80], url=result.url)
    return VideoShotResult(
        url=result.url,
        provider="pexels_stock",
        duration_s=req.duration_s,
        cost_inr_estimate=0.0,
    )


async def generate_with_fallback(req: VideoShotRequest) -> VideoShotResult:
    """Walk the quality ladder: Veo 3 → Veo 3 Fast → Pexels stock."""

    chain: list[VideoProvider] = ["gemini_veo3", "gemini_veo3_fast", "pexels_stock"]
    last_exc: Exception | None = None
    for provider in chain:
        try:
            return await generate_video_shot(req, provider)
        except Exception as e:
            log.warning("video_gen.fallback", from_provider=provider, error=str(e)[:200])
            last_exc = e
            continue
    if last_exc:
        raise last_exc
    raise RuntimeError("All video providers failed")
