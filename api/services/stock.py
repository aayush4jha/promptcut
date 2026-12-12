"""Stock b-roll lookup — Pixabay primary, Pexels as optional fallback.

Both are free for commercial use. Pixabay is still issuing API keys as of
Dec 2026; Pexels paused new key issuance.
"""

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
    if settings.pixabay_api_key:
        try:
            return await _find_via_pixabay(req)
        except Exception:
            if not settings.pexels_api_key:
                raise
    if settings.pexels_api_key:
        return await _find_via_pexels(req)
    raise RuntimeError(
        "No stock-video key set. Add PIXABAY_API_KEY (https://pixabay.com/api/docs/) "
        "or PEXELS_API_KEY to .env."
    )


# --- Pixabay --------------------------------------------------------------

_PIXABAY_ORIENT = {"portrait": "vertical", "landscape": "horizontal", "square": "all"}


async def _find_via_pixabay(req: StockRequest) -> StockResult:
    params = {
        "key": settings.pixabay_api_key,
        "q": _trim_query(req.query),
        "video_type": "all",
        "orientation": _PIXABAY_ORIENT.get(req.orientation, "all"),
        "per_page": 20,
        "safesearch": "true",
    }
    async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
        r = await client.get("https://pixabay.com/api/videos/", params=params)
        r.raise_for_status()
        data = r.json()

    hits = data.get("hits") or []
    for v in hits:
        duration = v.get("duration", 0)
        if req.min_duration_s <= duration <= req.max_duration_s:
            videos = v.get("videos") or {}
            # Pick the largest rendition we have.
            for size in ("large", "medium", "small", "tiny"):
                node = videos.get(size)
                if node and node.get("url"):
                    return StockResult(
                        url=node["url"],
                        provider="pixabay",
                        duration_s=duration,
                        attribution=v.get("user", ""),
                    )
    raise RuntimeError(f"No Pixabay video for query: {req.query[:80]}")


# --- Pexels (legacy fallback) --------------------------------------------

async def _find_via_pexels(req: StockRequest) -> StockResult:
    headers = {"Authorization": settings.pexels_api_key}
    params = {
        "query": _trim_query(req.query),
        "orientation": req.orientation,
        "per_page": 15,
    }
    async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
        r = await client.get(
            "https://api.pexels.com/videos/search",
            headers=headers,
            params=params,
        )
        r.raise_for_status()
        data = r.json()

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
    raise RuntimeError(f"No Pexels video for query: {req.query[:80]}")


def _trim_query(q: str) -> str:
    """Pixabay/Pexels both return 0 hits for long sentence prompts.
    Keep the first 4-5 content words."""
    words = [w for w in q.split() if w.lower() not in _STOPWORDS]
    return " ".join(words[:5])


_STOPWORDS = {
    "a", "an", "the", "of", "in", "on", "with", "and", "or", "to", "for", "by",
    "at", "from", "into", "over", "under", "near", "very", "soft", "subtle",
    "shot", "shots",
}
