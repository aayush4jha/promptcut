"""Brief parser — Gemini 2.5 Flash, free tier.

Takes a free-text D2C ad brief and produces a validated `ParsedBrief`.
"""

import json
from pathlib import Path

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from models.brief import ParsedBrief

_PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "brief_parser.txt"


def _load_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


def _client() -> genai.Client:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not set — grab one at https://aistudio.google.com/apikey")
    return genai.Client(api_key=settings.gemini_api_key)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def parse_brief(brief_text: str, client: genai.Client | None = None) -> ParsedBrief:
    """Convert a free-text D2C ad brief into a validated ParsedBrief."""

    client = client or _client()
    prompt = _load_prompt().format(brief_text=brief_text)

    response = client.models.generate_content(
        model=settings.default_llm_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ParsedBrief,
            temperature=0.1,
            max_output_tokens=4000,
        ),
    )

    # SDK returns the validated pydantic instance in .parsed when response_schema is set.
    parsed = getattr(response, "parsed", None)
    if isinstance(parsed, ParsedBrief):
        return parsed

    raw = (response.text or "").strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    data = json.loads(raw)
    return ParsedBrief(**data)
