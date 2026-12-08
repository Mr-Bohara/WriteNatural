"""Shared fixtures for the API tests.

The application is built with ``serve_frontend=False`` so probe routes can be
registered without the catch-all static mount shadowing them. Those probe routes
exist only inside tests; no fake endpoint ships in the application.
"""

from __future__ import annotations

from collections.abc import Callable

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.errors import (
    Conflict,
    DatabaseUnavailable,
    Forbidden,
    InvalidRequest,
    NotFound,
    RequestTimeout,
    TextTooLong,
    ValidationFailed,
)
from app.main import create_app
from app.schemas.text import TextRequest

# The Host policy accepts loopback names only, so tests use a loopback base URL.
BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def app() -> FastAPI:
    """A fresh application instance with the real handlers and middleware."""
    return create_app(serve_frontend=False)


@pytest.fixture
def client_factory(app: FastAPI) -> Callable[..., TestClient]:
    """Build clients for the fixture app, optionally raising server exceptions."""

    def _make(**kwargs: object) -> TestClient:
        return TestClient(app, base_url=BASE_URL, **kwargs)  # type: ignore[arg-type]

    return _make


@pytest.fixture
def app_with_probes(app: FastAPI) -> FastAPI:
    """Register routes that raise each documented error, plus a text echo route."""

    @app.get("/_test/invalid-request")
    def _invalid_request() -> None:
        raise InvalidRequest()

    @app.get("/_test/forbidden")
    def _forbidden() -> None:
        raise Forbidden()

    @app.get("/_test/not-found")
    def _not_found() -> None:
        raise NotFound()

    @app.get("/_test/conflict")
    def _conflict() -> None:
        raise Conflict()

    @app.get("/_test/too-long")
    def _too_long() -> None:
        raise TextTooLong(details={"max_words": 50_000, "received_words": 60_000})

    @app.get("/_test/validation-failed")
    def _validation_failed() -> None:
        raise ValidationFailed()

    @app.get("/_test/unavailable")
    def _unavailable() -> None:
        raise DatabaseUnavailable()

    @app.get("/_test/timeout")
    def _timeout() -> None:
        raise RequestTimeout()

    @app.get("/_test/unexpected")
    def _unexpected() -> None:
        raise RuntimeError("ZZ-MARKER-IN-EXCEPTION-MESSAGE")

    @app.post("/_test/text")
    def _echo_text(payload: TextRequest) -> dict[str, int]:
        return {"words": len(payload.text.split())}

    return app
