"""
FastAPI application entry point.

Start with:
  uvicorn app.main:app --host 0.0.0.0 --port 7860 --reload
"""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="OpenEnv – Email Triage Environment",
    description=(
        "A production-ready OpenEnv environment for simulating professional "
        "email triage and response automation. Implements reset(), step(), "
        "and state() per the OpenEnv specification."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

# ── Mount React UI at /ui ──────────────────────────────────────────────────
_UI_DIST = Path(__file__).parent.parent / "frontend" / "dist"

if _UI_DIST.exists():
    app.mount("/ui", StaticFiles(directory=str(_UI_DIST), html=True), name="ui")
    logger.info("UI dashboard mounted at /ui (from %s)", _UI_DIST)
else:
    logger.warning(
        "Frontend dist not found at %s — run: cd frontend && npm run build",
        _UI_DIST,
    )

# ── Routes ────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root() -> RedirectResponse:
    """Redirect root to UI dashboard (or docs if UI not built)."""
    if _UI_DIST.exists():
        return RedirectResponse(url="/ui/")
    return JSONResponse(
        content={
            "service": "openenv-email-triage",
            "version": "1.0.0",
            "status": "running",
            "ui": "/ui  (build frontend first: cd frontend && npm run build)",
            "docs": "/docs",
        }
    )


@app.get("/health", tags=["Health"])
async def health() -> JSONResponse:
    """Liveness probe."""
    return JSONResponse(content={"status": "ok", "ui_built": _UI_DIST.exists()})
