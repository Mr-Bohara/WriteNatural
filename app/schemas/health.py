"""Health response model (API_CONTRACT.md section 3.1)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Shape returned by GET /api/v1/health."""

    status: Literal["ok"] = Field(description="Server liveness.")
    version: str = Field(description="Application version.")
    database: Literal["ok", "unavailable"] = Field(
        description="Whether the SQLite file can be opened and queried."
    )
