import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from db import insert, many, now, one

router = APIRouter(prefix="/assets", tags=["assets"])

UPLOAD_ROOT = Path(__file__).parent.parent / "uploads"
UPLOAD_ROOT.mkdir(exist_ok=True)


@router.post("/upload")
async def upload(project_id: str, file: UploadFile = File(...)) -> dict:
    project = one("projects", project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    project_dir = UPLOAD_ROOT / project_id
    project_dir.mkdir(exist_ok=True)
    asset_id = f"asset_{uuid.uuid4().hex[:10]}"
    ext = Path(file.filename or "upload.bin").suffix or ".bin"
    dest = project_dir / f"{asset_id}{ext}"
    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    kind = "video" if ext.lower() in (".mp4", ".mov", ".webm") else "image"
    insert(
        "assets",
        {
            "id": asset_id,
            "project_id": project_id,
            "kind": kind,
            "filename": file.filename or dest.name,
            "local_path": str(dest),
            "created_at": now(),
        },
    )
    return {"id": asset_id, "kind": kind, "filename": file.filename, "url": f"/assets/{asset_id}/raw"}


@router.get("")
def list_assets(project_id: str) -> list[dict]:
    return many("assets", where="project_id = ?", params=(project_id,))


@router.get("/{asset_id}/raw")
def raw(asset_id: str) -> FileResponse:
    row = one("assets", asset_id)
    if not row:
        raise HTTPException(404, "Asset not found")
    return FileResponse(row["local_path"])
