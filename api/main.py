import tempfile
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from db import init_db
from routes import assets, brief, jobs, projects

app = FastAPI(title="Promptcut API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

app.include_router(brief.router)
app.include_router(projects.router)
app.include_router(assets.router)
app.include_router(jobs.router)

RENDER_ROOT = Path(tempfile.gettempdir())
app.mount("/files", StaticFiles(directory=str(RENDER_ROOT)), name="files")


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "promptcut-api", "version": "0.1.0"}
