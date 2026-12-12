"""Still image generation — Gemini image model, free tier."""

import asyncio
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings


@dataclass
class StillRequest:
    prompt: str
    aspect_ratio: str = "9:16"
    seed: int | None = None


@dataclass
class StillResult:
    url: str
    provider: str
    cost_inr_estimate: float


def _client() -> genai.Client:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    return genai.Client(api_key=settings.gemini_api_key)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
async def generate_still(req: StillRequest) -> StillResult:
    """Call Gemini image model from a worker thread (SDK is sync)."""

    def _run() -> str:
        client = _client()
        prompt = (
            f"{req.prompt}\n\nAspect ratio: {req.aspect_ratio}. "
            "Ad-grade, cinematic lighting, product-forward, no watermarks or text overlays."
        )
        response = client.models.generate_content(
            model=settings.image_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
            ),
        )
        for part in response.candidates[0].content.parts:
            if getattr(part, "inline_data", None) and part.inline_data.data:
                data = part.inline_data.data
                tmp = Path(tempfile.gettempdir()) / f"still-{int(time.time()*1000)}.png"
                tmp.write_bytes(data)
                return str(tmp)
        raise RuntimeError("Gemini image model returned no inline image")

    local_path = await asyncio.to_thread(_run)
    return StillResult(
        url=f"file://{local_path}",
        provider="gemini_image",
        cost_inr_estimate=0.0,
    )
