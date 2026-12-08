"""The API error contract: exception types, response builder, and handlers.

Every failure leaves the API in exactly one shape (API_CONTRACT.md section 2):

    {"error": {"code": "...", "message": "...", "details": {...}}}

Privacy rule (SECURITY_PRIVACY.md P5): messages and details never echo user
text, and the 500 handler logs only the exception's class name — a traceback
can contain the submitted text.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.schemas.errors import ErrorBody, ErrorDetail

logger = logging.getLogger("writenatural")


class AppError(Exception):
    """Base class for errors that map directly onto the documented contract."""

    status_code: int = 500
    code: str = "INTERNAL_ERROR"
    default_message: str = "An unexpected error occurred."

    def __init__(
        self,
        message: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.default_message
        self.details = dict(details or {})
        super().__init__(self.message)


class InvalidRequest(AppError):
    """400 INVALID_REQUEST: malformed or unreadable request body."""

    status_code = 400
    code = "INVALID_REQUEST"
    default_message = "The request body could not be read."


class Forbidden(AppError):
    """403 FORBIDDEN: the request did not come from the local application."""

    status_code = 403
    code = "FORBIDDEN"
    default_message = "This request is not allowed."


class NotFound(AppError):
    """404 NOT_FOUND: the requested record does not exist."""

    status_code = 404
    code = "NOT_FOUND"
    default_message = "The requested item was not found."


class Conflict(AppError):
    """409 CONFLICT: the record changed since the client read it."""

    status_code = 409
    code = "CONFLICT"
    default_message = "The item was changed by another request."


class TextTooLong(AppError):
    """413 TEXT_TOO_LONG: the text exceeds the configured limits."""

    status_code = 413
    code = "TEXT_TOO_LONG"
    default_message = "The text is longer than the allowed limit."


class ValidationFailed(AppError):
    """422 VALIDATION_ERROR: a field is present but invalid."""

    status_code = 422
    code = "VALIDATION_ERROR"
    default_message = "The request contains an invalid value."


class DatabaseUnavailable(AppError):
    """503 DATABASE_UNAVAILABLE: SQLite cannot be opened or written."""

    status_code = 503
    code = "DATABASE_UNAVAILABLE"
    default_message = "The local database is not available."


class RequestTimeout(AppError):
    """504 TIMEOUT: the request exceeded the server time limit (DEC-024)."""

    status_code = 504
    code = "TIMEOUT"
    default_message = "The request took too long and was stopped."


# Fallback mapping for HTTPExceptions raised by FastAPI/Starlette itself
# (for example an unknown path). Anything unlisted falls back by class of status.
_HTTP_STATUS_CODES: dict[int, str] = {
    400: "INVALID_REQUEST",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    409: "CONFLICT",
    413: "TEXT_TOO_LONG",
    422: "VALIDATION_ERROR",
    503: "DATABASE_UNAVAILABLE",
    504: "TIMEOUT",
}


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> JSONResponse:
    """Build a contract-shaped JSON error response."""
    body = ErrorBody(
        error=ErrorDetail(code=code, message=message, details=details or {})  # type: ignore[arg-type]
    )
    return JSONResponse(status_code=status_code, content=body.model_dump())


def _log_rejection(request: Request, status_code: int, code: str) -> None:
    """Record the outcome without any user text."""
    logger.info(
        "error method=%s path=%s status=%d code=%s",
        request.method,
        request.url.path,
        status_code,
        code,
    )


def _validation_details(
    exception: RequestValidationError,
) -> tuple[int, str, str, dict[str, Any]]:
    """Choose the contract response for a Pydantic validation failure.

    Three cases matter:
    * ``json_invalid`` — the body was not JSON at all -> 400.
    * ``text_too_long`` — a limit was exceeded -> 413 with the limits.
    * anything else -> 422 with the offending field locations.
    """
    errors = exception.errors()

    for error in errors:
        if error.get("type") == "text_too_long":
            context = dict(error.get("ctx") or {})
            return (
                413,
                "TEXT_TOO_LONG",
                "The text is longer than the allowed limit.",
                context,
            )

    if any(error.get("type") == "json_invalid" for error in errors):
        return (
            400,
            "INVALID_REQUEST",
            "The request body is not valid JSON.",
            {},
        )

    fields = [
        {
            "location": ".".join(str(part) for part in error.get("loc", ())),
            "type": str(error.get("type", "value_error")),
            "message": str(error.get("msg", "Invalid value.")),
        }
        for error in errors
    ]
    return (
        422,
        "VALIDATION_ERROR",
        "The request contains an invalid value.",
        {"fields": fields},
    )


def register_error_handlers(application: FastAPI) -> None:
    """Attach every contract error handler to the application."""

    @application.exception_handler(AppError)
    async def _handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        _log_rejection(request, exc.status_code, exc.code)
        return error_response(exc.status_code, exc.code, exc.message, exc.details)

    @application.exception_handler(RequestValidationError)
    async def _handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        status_code, code, message, details = _validation_details(exc)
        _log_rejection(request, status_code, code)
        return error_response(status_code, code, message, details)

    @application.exception_handler(StarletteHTTPException)
    async def _handle_http_error(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        code = _HTTP_STATUS_CODES.get(
            exc.status_code,
            "INVALID_REQUEST" if exc.status_code < 500 else "INTERNAL_ERROR",
        )
        _log_rejection(request, exc.status_code, code)
        return error_response(
            exc.status_code,
            code,
            str(exc.detail) if exc.detail else "The request could not be completed.",
        )

    @application.exception_handler(Exception)
    async def _handle_unexpected(
        request: Request, exc: Exception
    ) -> JSONResponse:
        # Only the class name: an exception message or traceback can carry user text.
        logger.error(
            "error method=%s path=%s status=500 code=INTERNAL_ERROR exception=%s",
            request.method,
            request.url.path,
            exc.__class__.__name__,
        )
        return error_response(
            500,
            "INTERNAL_ERROR",
            "An unexpected error occurred. Your text has not been changed.",
        )
