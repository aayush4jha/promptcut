import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from db import dumps, insert, loads, many, now, one

router = APIRouter(prefix="/projects", tags=["projects"])


class CreateBrandIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    profile: dict[str, Any] = Field(default_factory=dict)


class CreateProjectIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    brief_text: str = Field(..., min_length=20, max_length=5000)
    brand_id: str | None = None


class ProjectOut(BaseModel):
    id: str
    name: str
    brief_text: str
    brand_id: str | None
    status: str
    created_at: str


@router.post("/brands", response_model=dict)
def create_brand(body: CreateBrandIn) -> dict:
    brand_id = f"brand_{uuid.uuid4().hex[:10]}"
    insert(
        "brands",
        {
            "id": brand_id,
            "name": body.name,
            "profile_json": dumps(body.profile),
            "created_at": now(),
        },
    )
    return {"id": brand_id, "name": body.name, "profile": body.profile}


@router.get("/brands", response_model=list[dict])
def list_brands() -> list[dict]:
    rows = many("brands")
    return [{**r, "profile": loads(r.pop("profile_json"))} for r in rows]


@router.post("", response_model=ProjectOut)
def create_project(body: CreateProjectIn) -> dict:
    pid = f"proj_{uuid.uuid4().hex[:10]}"
    insert(
        "projects",
        {
            "id": pid,
            "brand_id": body.brand_id,
            "name": body.name,
            "brief_text": body.brief_text,
            "status": "draft",
            "created_at": now(),
        },
    )
    row = one("projects", pid)
    assert row
    return row


@router.get("", response_model=list[ProjectOut])
def list_projects() -> list[dict]:
    return many("projects")


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: str) -> dict:
    row = one("projects", project_id)
    if not row:
        raise HTTPException(404, "Project not found")
    return row
