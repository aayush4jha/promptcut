"""Lightweight SQLite storage for M1. Migrate to Postgres in M2."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

DB_PATH = Path(__file__).parent / "promptcut.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS brands (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    profile_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    brand_id TEXT,
    name TEXT NOT NULL,
    brief_text TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft',
    created_at TEXT NOT NULL,
    FOREIGN KEY (brand_id) REFERENCES brands(id)
);

CREATE TABLE IF NOT EXISTS assets (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    filename TEXT NOT NULL,
    local_path TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    edl_json TEXT,
    master_url TEXT,
    variant_urls_json TEXT,
    error_message TEXT,
    cost_inr REAL DEFAULT 0,
    elapsed_s REAL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(id)
);
"""


def init_db() -> None:
    con = sqlite3.connect(DB_PATH)
    con.executescript(SCHEMA)
    con.close()


@contextmanager
def conn() -> Iterator[sqlite3.Connection]:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def now() -> str:
    return datetime.utcnow().isoformat()


def insert(table: str, row: dict[str, Any]) -> None:
    cols = ",".join(row.keys())
    placeholders = ",".join("?" for _ in row)
    with conn() as c:
        c.execute(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})", tuple(row.values()))


def update(table: str, pk: str, patch: dict[str, Any]) -> None:
    patch = {**patch, "updated_at": now()} if "updated_at" in patch or table == "jobs" else patch
    set_clause = ",".join(f"{k}=?" for k in patch)
    with conn() as c:
        c.execute(f"UPDATE {table} SET {set_clause} WHERE id=?", (*patch.values(), pk))


def one(table: str, pk: str) -> dict | None:
    with conn() as c:
        row = c.execute(f"SELECT * FROM {table} WHERE id=?", (pk,)).fetchone()
    return dict(row) if row else None


def many(table: str, where: str = "", params: tuple = (), order_by: str = "created_at DESC") -> list[dict]:
    sql = f"SELECT * FROM {table}"
    if where:
        sql += f" WHERE {where}"
    sql += f" ORDER BY {order_by}"
    with conn() as c:
        rows = c.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def dumps(obj: Any) -> str:
    return json.dumps(obj, default=str)


def loads(s: str | None) -> Any:
    return json.loads(s) if s else None
