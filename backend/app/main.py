from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.api import (
    routes_candidate_reports,
    routes_cases,
    routes_events,
    routes_feedback,
    routes_provider,
    routes_reports,
    routes_review_state,
)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Industrial Cognitive Phase 2",
        description="Provider-gated cognitive assistant prototype with fake provider adapters.",
        version="0.1.0",
    )
    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    app.include_router(routes_events.router, prefix="/api", tags=["events"])
    app.include_router(routes_reports.router, prefix="/api", tags=["reports"])
    app.include_router(routes_feedback.router, prefix="/api", tags=["feedback"])
    app.include_router(routes_review_state.router, prefix="/api", tags=["review-state"])
    app.include_router(routes_cases.router, prefix="/api", tags=["cases"])
    app.include_router(routes_candidate_reports.router, prefix="/api", tags=["candidate-reports"])
    app.include_router(routes_provider.router, prefix="/api", tags=["provider"])

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(static_dir / "index.html")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "app": "industrial-cognitive-phase2"}

    return app


app = create_app()
