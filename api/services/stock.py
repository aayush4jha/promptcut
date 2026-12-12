"""Stock b-roll lookup via Pexels (free) with Storyblocks fallback."""

from dataclasses import dataclass

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings


@dataclass
class StockRequest:
    query: str
    orientation: str = "portrait"
    min_duration_s: float = 2
    max_duration_s: float = 15


@dataclass
class StockResult:
    url: str
    provider: str
    duration_s: float
    attribution: str


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=1, max=4))
async def find_video(req: StockRequest) -> StockResult:
    """Pexels returns direct MP4 links — commercial use OK with attribution."""

    pexels_key = getattr(settings, "pexels_api_key", None)
    if not pexels_key:
        pexels_key = ""
    headers = {"Authorization": pexels_key or "pexels-anon"}
    params = {
        "query": req.query,
        "orientation": req.orientation,
        "per_page": 15,
    }
    async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
        response = await client.get(
            "https://api.pexels.com/videos/search",
            headers=headers,
            params=params,
        )
        response.raise_for_status()
        data = response.json()

    videos = data.get("videos") or []
    for v in videos:
        duration = v.get("duration", 0)
        if req.min_duration_s <= duration <= req.max_duration_s:
            files = sorted(v["video_files"], key=lambda f: f.get("width", 0), reverse=True)
            return StockResult(
                url=files[0]["link"],
                provider="pexels",
                duration_s=duration,
                attribution=v.get("user", {}).get("name", ""),
            )
    raise RuntimeError(f"No stock video for query: {req.query}")
