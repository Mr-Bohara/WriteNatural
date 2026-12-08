"""Health endpoint. Router only: no business rules, no SQL."""

from __future__ import annotations

from fastapi import APIRouter

from app.config import settings
from app.db.connection import is_available
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Report liveness, version, and whether the database is reachable."""
    return HealthResponse(
        status="ok",
        version=settings.version,
        database="ok" if is_available(settings.db_path) else "unavailable",
    )
