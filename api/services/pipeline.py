"""The end-to-end pipeline orchestrator.

brief text → ParsedBrief → EDL → assets → VO + music → assembled MP4.
Also produces the variant fan-out (hooks, CTAs, aspect ratios).
"""

import asyncio
import io
import tempfile
import time
import uuid
import wave
from dataclasses import dataclass, field
from pathlib import Path

import structlog

from models.brief import BriefRequest, ParsedBrief
from models.edl import EditDecisionList, Shot, ShotSource
from services.assembly import assemble
from services.asset_router import resolve_shot
from services.brief_parser import parse_brief
from services.music import MusicRequest, generate_music
from services.shot_planner import plan_shots
from services.variants import generate_full_variant_set
from services.voiceover import DEFAULT_VOICE_IDS, VoiceoverRequest, synthesize

log = structlog.get_logger(__name__)


@dataclass
class PipelineOutput:
    master_path: Path
    variant_paths: list[Path] = field(default_factory=list)
    edl: EditDecisionList | None = None
    cost_inr_actual: float = 0.0
    duration_s_elapsed: float = 0.0


async def run_full_pipeline(
    brief_text: str,
    user_asset_paths: dict[str, str] | None = None,
    brand_profile: dict | None = None,
    voice_id_override: str | None = None,
    include_variants: bool = True,
    output_dir: Path | None = None,
) -> PipelineOutput:
    """Full flow: brief → EDL → assets → VO + music → assembled MP4 + variants."""

    t0 = time.perf_counter()
    user_asset_paths = user_asset_paths or {}
    output_dir = output_dir or Path(tempfile.mkdtemp(prefix="promptcut_out_"))
    output_dir.mkdir(parents=True, exist_ok=True)

    log.info("pipeline.start", chars=len(brief_text))
    parsed = parse_brief(brief_text)
    log.info("pipeline.parsed", campaign=parsed.campaign_name)

    user_assets_meta = [
        {"id": aid, "kind": "video", "note": "client-uploaded"}
        for aid in user_asset_paths
    ]
    edl = plan_shots(parsed, user_assets=user_assets_meta, brand_profile=brand_profile or {})
    log.info("pipeline.edl", shots=len(edl.shots), duration=edl.duration_s)

    shot_tasks = {
        shot.shot_id: asyncio.create_task(
            resolve_shot(shot, edl.aspect_ratio, user_asset_paths)
        )
        for shot in edl.shots
        if shot.source != ShotSource.text_only
    }
    shot_paths: dict[str, Path] = {}
    for sid, task in shot_tasks.items():
        shot_paths[sid] = await task

    vo_text = _concat_vo(edl.shots)
    vo_path: Path | None = None
    if vo_text:
        voice_id = voice_id_override or (brand_profile or {}).get(
            "voice_id", DEFAULT_VOICE_IDS["en_female_warm"]
        )
        vo = await synthesize(VoiceoverRequest(text=vo_text, voice_id=voice_id))
        vo_path = output_dir / f"vo-{edl.edl_id}.mp3"
        vo_path.write_bytes(vo.audio_bytes)

    music_path: Path | None = None
    music_track = next((t for t in edl.audio_tracks if t.kind == "music"), None)
    if music_track:
        music = await generate_music(
            MusicRequest(
                mood=_infer_mood(music_track.source_ref),
                duration_s=edl.duration_s,
            )
        )
        if music.provider == "none" or not music.url:
            log.info("pipeline.music.skip", reason="library_empty")
        else:
            music_path = await _fetch_music(music.url, output_dir / f"music-{edl.edl_id}.mp3")

    master_path = output_dir / f"{edl.edl_id}.mp4"
    await assemble(
        edl=edl,
        shot_paths=shot_paths,
        vo_path=vo_path,
        music_path=music_path,
        output_path=master_path,
    )
    log.info("pipeline.master", path=str(master_path))

    variant_paths: list[Path] = []
    if include_variants:
        domain = (brand_profile or {}).get("domain", "")
        variants = generate_full_variant_set(edl, domain=domain)
        for v in variants[1:]:
            v_path = output_dir / f"{v.edl_id}.mp4"
            await assemble(
                edl=v,
                shot_paths=shot_paths,
                vo_path=vo_path,
                music_path=music_path,
                output_path=v_path,
            )
            variant_paths.append(v_path)

    elapsed = time.perf_counter() - t0
    log.info("pipeline.done", elapsed_s=round(elapsed, 2), variants=len(variant_paths))

    return PipelineOutput(
        master_path=master_path,
        variant_paths=variant_paths,
        edl=edl,
        duration_s_elapsed=elapsed,
    )


def _concat_vo(shots: list[Shot]) -> str:
    parts = [s.voiceover.strip() for s in shots if s.voiceover]
    return " ".join(parts)


def _infer_mood(source_ref: str) -> str:
    ref = source_ref.lower()
    for mood in ("upbeat", "chill", "cinematic", "emotional", "corporate", "tense"):
        if mood in ref:
            return mood
    return "upbeat"


async def _fetch_music(url: str, dest: Path) -> Path:
    """Fetch a music bed. Handles `file://` URLs (local library) and http(s)."""
    import shutil
    import httpx

    if url.startswith("file://"):
        src = Path(url[len("file://"):])
        shutil.copyfile(src, dest)
        return dest

    async with httpx.AsyncClient(timeout=httpx.Timeout(60)) as client:
        r = await client.get(url)
        r.raise_for_status()
        dest.write_bytes(r.content)
    return dest
