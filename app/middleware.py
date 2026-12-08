"""Request policy for a loopback-only server.

Three controls are enforced here (SECURITY_PRIVACY.md sections 4.1-4.2,
API_CONTRACT.md section 3.10):

1. ``Host`` must be a loopback name, which blocks DNS-rebinding attempts.
2. A state-changing request must be JSON and, when a browser sends ``Origin``,
   that origin must be loopback. Failures return 403 FORBIDDEN (T2, DEC-025).
   The multipart import path is the single documented exception.
3. Every response carries the Content Security Policy.

Each request is logged with method, path, status, duration and body size — never
text. A declared ``Content-Length`` above the configured maximum is rejected
before the body is read (K-7).
"""

from __future__ import annotations

import logging
import time
from urllib.parse import urlsplit

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.config import settings
from app.errors import error_response

logger = logging.getLogger("writenatural")

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; img-src 'self' data:; style-src 'self'; "
    "script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'"
)

_STATE_CHANGING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
_LOOPBACK_HOSTNAMES = frozenset({"127.0.0.1", "localhost", "::1"})
# The only endpoint allowed to send a non-JSON body (DEC-025).
_MULTIPART_PATHS = frozenset({"/api/v1/documents/import"})

_JSON_CONTENT_TYPE = "application/json"
_FORBIDDEN_MESSAGE = "This request is not allowed."


def _hostname_from_host_header(value: str) -> str:
    """Return the host part of a Host header, dropping any port."""
    if value.startswith("["):
        end = value.find("]")
        return value[1:end] if end != -1 else value
    return value.rsplit(":", 1)[0] if ":" in value else value


def _host_is_loopback(value: str) -> bool:
    return bool(value) and _hostname_from_host_header(value) in _LOOPBACK_HOSTNAMES


def _origin_is_loopback(value: str) -> bool:
    parts = urlsplit(value)
    return parts.scheme in {"http", "https"} and parts.hostname in _LOOPBACK_HOSTNAMES


def _content_type_is_json(request: Request) -> bool:
    header = request.headers.get("content-type", "")
    return header.split(";", 1)[0].strip().lower() == _JSON_CONTENT_TYPE


def _declared_body_too_large(request: Request) -> bool:
    """Reject an oversized body from its Content-Length before reading it.

    A missing or unparsable header is left to the framework; the schema limits
    still bound the accepted text.
    """
    header = request.headers.get("content-length")
    if header is None:
        return False
    try:
        declared = int(header)
    except ValueError:
        return False
    return declared > settings.max_body_bytes


class LocalRequestPolicy(BaseHTTPMiddleware):
    """Enforce loopback-only access, JSON bodies and the CSP header."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        started = time.perf_counter()

        if not _host_is_loopback(request.headers.get("host", "")):
            return self._reject(request, started)

        if _declared_body_too_large(request):
            return self._reject_too_large(request, started)

        if request.method in _STATE_CHANGING_METHODS:
            origin = request.headers.get("origin")
            if origin is not None and not _origin_is_loopback(origin):
                return self._reject(request, started)
            if (
                request.url.path not in _MULTIPART_PATHS
                and not _content_type_is_json(request)
            ):
                return self._reject(request, started)

        response = await call_next(request)
        response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
        self._log_request(request, response.status_code, started)
        return response

    def _reject(self, request: Request, started: float) -> Response:
        """Answer 403 in the contract shape and record the event."""
        response = error_response(403, "FORBIDDEN", _FORBIDDEN_MESSAGE)
        response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
        self._log_request(request, 403, started)
        return response

    def _reject_too_large(self, request: Request, started: float) -> Response:
        """Answer 413 without reading an oversized body (K-7)."""
        response = error_response(
            413,
            "TEXT_TOO_LONG",
            "The request body is larger than the allowed limit.",
            {"max_body_bytes": settings.max_body_bytes},
        )
        response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
        self._log_request(request, 413, started)
        return response

    @staticmethod
    def _log_request(request: Request, status: int, started: float) -> None:
        duration_ms = (time.perf_counter() - started) * 1000
        logger.info(
            "request method=%s path=%s status=%d duration_ms=%.1f body_bytes=%s",
            request.method,
            request.url.path,
            status,
            duration_ms,
            request.headers.get("content-length", "0"),
        )
