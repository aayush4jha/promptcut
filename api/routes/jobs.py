import asyncio
import tempfile
import traceback
import uuid
from pathlib import Path

import structlog
from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from tenacity import RetryError

from db import dumps, insert, loads, many, now, one, update
from services.pipeline import run_full_pipeline

RENDER_ROOT = Path(tempfile.gettempdir())

log = structlog.get_logger(__name__)


def _unwrap(e: BaseException) -> BaseException:
    """Strip nested RetryError/__cause__ wrappers until the real exception surfaces."""
    seen: set[int] = set()
    cur: BaseException = e
    for _ in range(10):
        if id(cur) in seen:
            break
        seen.add(id(cur))
        if isinstance(cur, RetryError) and cur.last_attempt is not None:
            try:
                nxt = cur.last_attempt.exception()
                if nxt is not None and nxt is not cur:
                    cur = nxt
                    continue
            except Exception:
                return cur
        if cur.__cause__ is not None and cur.__cause__ is not cur:
            cur = cur.__cause__
            continue
        break
    return cur

router = APIRouter(prefix="/jobs", tags=["jobs"])


class CreateJobIn(BaseModel):
    project_id: str
    include_variants: bool = True


class JobOut(BaseModel):
    id: str
    project_id: str
    kind: str
    status: str
    master_url: str | None = None
    variant_urls: list[str] = []
    cost_inr: float = 0.0
    elapsed_s: float = 0.0
    error_message: str | None = None
    edl: dict | None = None
    created_at: str
    updated_at: str


def _row_to_job(row: dict) -> JobOut:
    return JobOut(
        id=row["id"],
        project_id=row["project_id"],
        kind=row["kind"],
        status=row["status"],
        master_url=row.get("master_url"),
        variant_urls=loads(row.get("variant_urls_json")) or [],
        cost_inr=row.get("cost_inr", 0.0),
        elapsed_s=row.get("elapsed_s", 0.0),
        error_message=row.get("error_message"),
        edl=loads(row.get("edl_json")),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.post("", response_model=JobOut)
def create_job(body: CreateJobIn, bg: BackgroundTasks) -> JobOut:
    project = one("projects", body.project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    job_id = f"job_{uuid.uuid4().hex[:10]}"
    insert(
        "jobs",
        {
            "id": job_id,
            "project_id": body.project_id,
            "kind": "full_campaign",
            "status": "queued",
            "created_at": now(),
            "updated_at": now(),
        },
    )

    bg.add_task(_run_job, job_id, project["brief_text"], body.include_variants)

    row = one("jobs", job_id)
    assert row
    return _row_to_job(row)


def _run_job(job_id: str, brief_text: str, include_variants: bool) -> None:
    update("jobs", job_id, {"status": "running", "updated_at": now()})
    try:
        out_dir = RENDER_ROOT / "promptcut_renders" / job_id
        out_dir.mkdir(parents=True, exist_ok=True)
        out = asyncio.run(
            run_full_pipeline(
                brief_text=brief_text,
                include_variants=include_variants,
                output_dir=out_dir,
            )
        )
        url_prefix = f"/files/promptcut_renders/{job_id}"
        update(
            "jobs",
            job_id,
            {
                "status": "done",
                "master_url": f"{url_prefix}/{out.master_path.name}",
                "variant_urls_json": dumps([f"{url_prefix}/{p.name}" for p in out.variant_paths]),
                "edl_json": dumps(out.edl.model_dump() if out.edl else None),
                "elapsed_s": out.duration_s_elapsed,
                "cost_inr": out.cost_inr_actual,
                "updated_at": now(),
            },
        )
    except Exception as e:
        inner = _unwrap(e)
        tb = "".join(traceback.format_exception(type(inner), inner, inner.__traceback__))
        log.error("job.failed", job_id=job_id, error=repr(inner), traceback=tb)
        msg = f"{type(inner).__name__}: {str(inner)[:400]}"
        update(
            "jobs",
            job_id,
            {"status": "failed", "error_message": msg, "updated_at": now()},
        )


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: str) -> JobOut:
    row = one("jobs", job_id)
    if not row:
        raise HTTPException(404, "Job not found")
    return _row_to_job(row)


@router.get("", response_model=list[JobOut])
def list_jobs(project_id: str | None = None) -> list[JobOut]:
    if project_id:
        rows = many("jobs", where="project_id = ?", params=(project_id,))
    else:
        rows = many("jobs")
    return [_row_to_job(r) for r in rows]
