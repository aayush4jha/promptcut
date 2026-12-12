"""Shot planner — Gemini 2.5 Pro for reasoning-heavy EDL generation.

Takes a ParsedBrief and produces a fully-renderable EditDecisionList.
"""

import json
import secrets
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from models.brief import ParsedBrief, Platform
from models.edl import EditDecisionList

_PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "shot_planner.txt"


_PRIMARY_ASPECT = {
    Platform.reels: "9:16",
    Platform.shorts: "9:16",
    Platform.tiktok: "9:16",
    Platform.youtube_shorts: "9:16",
    Platform.meta_feed: "1:1",
    Platform.youtube_preroll: "16:9",
}


def _load_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


def _new_edl_id() -> str:
    return f"edl_{secrets.token_hex(4)}"


def _client() -> genai.Client:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not set — grab one at https://aistudio.google.com/apikey")
    return genai.Client(api_key=settings.gemini_api_key)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=12))
def plan_shots(
    brief: ParsedBrief,
    user_assets: list[dict[str, Any]] | None = None,
    brand_profile: dict[str, Any] | None = None,
    client: genai.Client | None = None,
) -> EditDecisionList:
    """Convert a parsed brief into a complete, renderable EDL."""

    client = client or _client()
    prompt = _load_prompt().format(
        brief_json=brief.model_dump_json(indent=2),
        user_assets_json=json.dumps(user_assets or [], indent=2),
        brand_profile_json=json.dumps(brand_profile or {}, indent=2),
    )

    response = client.models.generate_content(
        model=settings.planner_llm_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=EditDecisionList,
            temperature=0.3,
            max_output_tokens=8000,
        ),
    )

    parsed = getattr(response, "parsed", None)
    if isinstance(parsed, EditDecisionList):
        edl = parsed
    else:
        raw = (response.text or "").strip()
        if raw.startswith("```"):
            raw = raw.strip("`")
            if raw.lower().startswith("json"):
                raw = raw[4:]
            raw = raw.strip()
        data = json.loads(raw)
        if "edl_id" not in data or not data["edl_id"]:
            data["edl_id"] = _new_edl_id()
        if "aspect_ratio" not in data:
            data["aspect_ratio"] = _PRIMARY_ASPECT.get(brief.platforms[0], "9:16")
        edl = EditDecisionList(**data)

    if not edl.edl_id:
        edl.edl_id = _new_edl_id()

    _validate_edl(edl, brief.duration_s)
    return edl


def _validate_edl(edl: EditDecisionList, expected_duration: float) -> None:
    if not edl.shots:
        raise ValueError("EDL has no shots")
    if edl.shots[0].start_s != 0:
        raise ValueError(f"First shot must start at 0, got {edl.shots[0].start_s}")
    for i in range(1, len(edl.shots)):
        prev = edl.shots[i - 1]
        cur = edl.shots[i]
        if abs(cur.start_s - prev.end_s) > 0.01:
            raise ValueError(
                f"Shots must be contiguous. Shot {prev.shot_id} ends at {prev.end_s} "
                f"but shot {cur.shot_id} starts at {cur.start_s}"
            )
        if cur.end_s <= cur.start_s:
            raise ValueError(f"Shot {cur.shot_id} has invalid duration")
    last_end = edl.shots[-1].end_s
    if abs(last_end - expected_duration) > 0.1:
        raise ValueError(
            f"EDL duration {last_end}s does not match expected {expected_duration}s"
        )
