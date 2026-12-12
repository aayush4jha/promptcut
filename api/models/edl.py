from enum import Enum

from pydantic import BaseModel, Field


class ShotSource(str, Enum):
    user_upload = "user_upload"
    ai_generated = "ai_generated"
    stock = "stock"
    text_only = "text_only"


class Transition(str, Enum):
    cut = "cut"
    fade = "fade"
    dip_to_black = "dip_to_black"
    swipe_left = "swipe_left"
    swipe_up = "swipe_up"
    zoom_in = "zoom_in"


class CaptionStyle(str, Enum):
    none = "none"
    bottom_block = "bottom_block"
    karaoke = "karaoke"
    pop_word = "pop_word"
    full_screen = "full_screen"


class Shot(BaseModel):
    shot_id: str = Field(..., description="Unique within the EDL, e.g. s01")
    start_s: float = Field(..., ge=0)
    end_s: float = Field(..., ge=0)
    source: ShotSource
    source_ref: str = Field(
        ...,
        description=(
            "For ai_generated: the gen prompt. "
            "For user_upload: the asset id. "
            "For stock: search query. "
            "For text_only: the text content."
        ),
    )
    caption: str | None = None
    caption_style: CaptionStyle = CaptionStyle.none
    transition_in: Transition = Transition.cut
    voiceover: str | None = Field(default=None, description="VO text (ElevenLabs will render)")
    notes: str | None = None


class AudioTrack(BaseModel):
    kind: str = Field(..., description="music | vo | sfx")
    source_ref: str
    start_s: float = 0
    volume_db: float = 0


class EditDecisionList(BaseModel):
    """The complete recipe for one rendered video."""

    edl_id: str
    campaign_name: str
    duration_s: float
    aspect_ratio: str = Field(..., description="e.g. 9:16, 1:1, 16:9")
    shots: list[Shot] = Field(..., min_length=1)
    audio_tracks: list[AudioTrack] = Field(default_factory=list)
    captions_font: str = "Inter"
    captions_color: str = "#FFFFFF"
    brand_colors: list[str] = Field(default_factory=list)
    logo_overlay_asset_id: str | None = None
