"""Music bed selection — royalty-free local library, zero API cost.

Drop MP3 beds into `api/assets/music/<mood>/*.mp3`. On each render the
service picks one at random for the requested mood. If no bed is found,
the service returns a `provider="none"` result and the pipeline renders
the master with VO-only audio.

Supported moods: upbeat, chill, cinematic, emotional, corporate, tense.
"""

import random
from dataclasses import dataclass
from pathlib import Path

import structlog

log = structlog.get_logger(__name__)

MUSIC_ROOT = Path(__file__).parent.parent / "assets" / "music"
SUPPORTED_MOODS = ("upbeat", "chill", "cinematic", "emotional", "corporate", "tense")


@dataclass
class MusicRequest:
    mood: str
    duration_s: float
    bpm_hint: int | None = None
    style_tags: list[str] | None = None


@dataclass
class MusicResult:
    url: str
    duration_s: float
    provider: str
    cost_inr_estimate: float


async def generate_music(req: MusicRequest) -> MusicResult:
    """Pick a bed from the local library. Returns a `file://` URL."""

    mood = req.mood if req.mood in SUPPORTED_MOODS else "upbeat"
    mood_dir = MUSIC_ROOT / mood
    picked = _pick_bed(mood_dir)

    if picked is None:
        # Try any mood dir before giving up.
        for alt in SUPPORTED_MOODS:
            picked = _pick_bed(MUSIC_ROOT / alt)
            if picked is not None:
                log.warning("music.mood_empty", requested=mood, used=alt)
                break

    if picked is None:
        log.warning("music.library_empty", path=str(MUSIC_ROOT))
        return MusicResult(
            url="",
            duration_s=0.0,
            provider="none",
            cost_inr_estimate=0.0,
        )

    return MusicResult(
        url=f"file://{picked}",
        duration_s=req.duration_s,
        provider="library",
        cost_inr_estimate=0.0,
    )


def _pick_bed(mood_dir: Path) -> Path | None:
    if not mood_dir.is_dir():
        return None
    beds = sorted(p for p in mood_dir.iterdir() if p.suffix.lower() in {".mp3", ".wav", ".m4a"})
    if not beds:
        return None
    return random.choice(beds)
