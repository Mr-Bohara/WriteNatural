"""Error response models (API_CONTRACT.md section 2).

The API has exactly one error shape. Models live here so routers, handlers and
tests share one definition rather than each describing the shape in prose.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

ErrorCode = Literal[
    "INVALID_REQUEST",
    "FORBIDDEN",
    "NOT_FOUND",
    "CONFLICT",
    "TEXT_TOO_LONG",
    "VALIDATION_ERROR",
    "INTERNAL_ERROR",
    "DATABASE_UNAVAILABLE",
    "TIMEOUT",
]


class ErrorDetail(BaseModel):
    """Machine-readable code, human message, and structured context."""

    code: ErrorCode = Field(description="Stable error code from the API contract.")
    message: str = Field(description="Plain-English message safe to show the user.")
    details: dict[str, Any] = Field(
        default_factory=dict,
        description="Structured context (counts, limits). Never user text.",
    )


class ErrorBody(BaseModel):
    """Top-level envelope returned by every failing request."""

    error: ErrorDetail
