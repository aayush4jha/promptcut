"""Text-to-speech via Microsoft edge-tts.

Totally free, no API key. ~400 neural voices across 70+ languages including
en-IN, hi-IN, ta-IN, etc. Quality is well above gTTS and close to ElevenLabs
monolingual for straight read-throughs.
"""

from dataclasses import dataclass

import edge_tts

from config import settings

# Keys match the old ElevenLabs map so callers don't have to change.
DEFAULT_VOICE_IDS = {
    "en_female_warm": "en-US-JennyNeural",
    "en_male_bold": "en-US-GuyNeural",
    "en_in_female": "en-IN-NeerjaNeural",
    "en_in_male": "en-IN-PrabhatNeural",
    "hi_female_warm": "hi-IN-SwaraNeural",
    "hi_male_neutral": "hi-IN-MadhurNeural",
}


@dataclass
class VoiceoverRequest:
    text: str
    voice_id: str = DEFAULT_VOICE_IDS["en_in_female"]
    rate: str = "+0%"
    pitch: str = "+0Hz"
    # kept for API compatibility with older callers
    model_id: str = "edge-tts"
    stability: float = 0.0
    similarity: float = 0.0


@dataclass
class VoiceoverResult:
    audio_bytes: bytes
    duration_s_estimate: float
    cost_inr_estimate: float


async def synthesize(req: VoiceoverRequest) -> VoiceoverResult:
    voice = req.voice_id or settings.tts_voice_default_en
    communicate = edge_tts.Communicate(
        text=req.text,
        voice=voice,
        rate=req.rate,
        pitch=req.pitch,
    )
    chunks: list[bytes] = []
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            chunks.append(chunk["data"])
    audio = b"".join(chunks)
    if not audio:
        raise RuntimeError(f"edge-tts returned no audio for voice {voice!r}")

    # ~15 chars/second is close enough for UI estimates; the assembler
    # uses the real MP3 duration from ffprobe.
    return VoiceoverResult(
        audio_bytes=audio,
        duration_s_estimate=len(req.text) / 15.0,
        cost_inr_estimate=0.0,
    )


async def clone_voice(brand_name: str, sample_audio_paths: list[str]) -> str:
    """Brand voice cloning is not available on the free stack.

    Returns the default female Indian English voice as a placeholder so
    callers still get a usable voice id.
    """
    return DEFAULT_VOICE_IDS["en_in_female"]
