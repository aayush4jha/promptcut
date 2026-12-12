from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Platform(str, Enum):
    reels = "reels"
    shorts = "shorts"
    meta_feed = "meta_feed"
    tiktok = "tiktok"
    youtube_preroll = "youtube_preroll"
    youtube_shorts = "youtube_shorts"


class Tone(str, Enum):
    energetic = "energetic"
    aspirational = "aspirational"
    educational = "educational"
    humorous = "humorous"
    emotional = "emotional"
    bold = "bold"
    minimal = "minimal"


class ColorGrade(str, Enum):
    warm = "warm"
    cool = "cool"
    natural = "natural"
    high_contrast = "high_contrast"
    pastel = "pastel"
    cinematic = "cinematic"


class MusicMood(str, Enum):
    upbeat = "upbeat"
    chill = "chill"
    cinematic = "cinematic"
    tense = "tense"
    emotional = "emotional"
    corporate = "corporate"


class Language(str, Enum):
    en = "en"
    hi = "hi"
    ta = "ta"
    te = "te"
    mr = "mr"
    bn = "bn"
    kn = "kn"
    gu = "gu"


class ParsedBrief(BaseModel):
    """Structured output from a free-text client brief."""

    campaign_name: str = Field(..., description="Short name for the campaign")
    product_name: str = Field(..., description="Product being advertised")
    duration_s: int = Field(..., ge=5, le=90, description="Target hero video duration in seconds")
    platforms: list[Platform] = Field(..., min_length=1)
    languages: list[Language] = Field(default_factory=lambda: [Language.en])
    tone: Tone
    hook: str = Field(..., description="The opening attention-grab, 1 sentence")
    key_benefits: list[str] = Field(..., min_length=1, max_length=5)
    cta: str = Field(..., description="The call-to-action, 1 sentence")
    num_variants: int = Field(default=10, ge=1, le=50)
    music_mood: MusicMood
    color_grade: ColorGrade
    target_audience: str = Field(..., description="Who this ad is for")
    brand_do_nots: list[str] = Field(default_factory=list, description="Hard-no visual/claim rules")
    confidence: Literal["high", "medium", "low"] = Field(
        default="high", description="Parser's confidence that the brief was fully specified"
    )
    ambiguities: list[str] = Field(
        default_factory=list,
        description="Specific things the client didn't specify that we had to guess",
    )


class BriefRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=5000)
    client_name: str | None = None
    brand_profile_id: str | None = None
