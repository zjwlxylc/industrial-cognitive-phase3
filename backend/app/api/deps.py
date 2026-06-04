from __future__ import annotations

import os
from pathlib import Path

from backend.app.services.feedback_service import FeedbackService
from backend.app.services.review_state_service import ReviewStateService
from backend.app.services.review_service import ReviewService


def project_root() -> Path:
    return Path(__file__).resolve().parents[3]


def fixture_root() -> Path:
    return project_root() / "fixtures" / "current_snapshot"


def review_db_path() -> Path:
    configured = os.getenv("INDUSTRIAL_MVP_REVIEW_DB")
    if configured:
        return Path(configured)
    return project_root() / "data" / "review_state.db"


def review_state_service() -> ReviewStateService:
    return ReviewStateService(fixture_root(), review_db_path())


def review_service() -> ReviewService:
    return ReviewService(fixture_root(), review_state_service())


def feedback_service() -> FeedbackService:
    return FeedbackService(review_state_service())
