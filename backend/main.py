"""FastAPI server for the Day 1 DevOps Newspaper."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.config import CORS_ORIGINS, DEFAULT_DEVOPS_TEAM
from backend.db import get_conn
from backend.newspaper import build_devops_newspaper, build_meta, get_data_quality, get_source_rows

app = FastAPI(title="Innovative Newspaper API — DevOps Edition", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/meta")
def meta():
    return build_meta()


@app.get("/api/newspaper/devops")
def devops_newspaper(
    team: str = Query(default=DEFAULT_DEVOPS_TEAM),
    as_of: str | None = Query(default=None),
):
    try:
        return build_devops_newspaper(team=team, as_of=as_of)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/source/devops")
def source_devops(
    number_id: str = Query(...),
    edition: str = Query(...),
    team: str = Query(default=DEFAULT_DEVOPS_TEAM),
    as_of: str | None = Query(default=None),
):
    try:
        return get_source_rows(number_id=number_id, edition=edition, team=team, as_of=as_of)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/data-quality")
def data_quality():
    with get_conn() as conn:
        return get_data_quality(conn)
