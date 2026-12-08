"""Logs record counts and codes, never user text (SECURITY_PRIVACY.md P5, 4.5)."""

from __future__ import annotations

from logging.handlers import RotatingFileHandler

from fastapi import FastAPI

from app.config import settings
from app.logging_config import (
    BACKUP_COUNT,
    LOG_FILENAME,
    MAX_BYTES,
    configure_logging,
)

TEXT_MARKER = "ZZ-LOG-TEXT-MARKER-8f21"
EXCEPTION_MARKER = "ZZ-MARKER-IN-EXCEPTION-MESSAGE"


def _log_contents() -> str:
    configure_logging(settings.log_dir)
    path = settings.log_dir / LOG_FILENAME
    assert path.exists(), "the application must write its log under data/logs/"
    return path.read_text(encoding="utf-8")


def test_requests_are_logged_without_text(
    app_with_probes: FastAPI, client_factory
) -> None:
    before = _log_contents().count("request method=")

    client = client_factory(raise_server_exceptions=False)
    client.post("/_test/text", json={"text": f"{TEXT_MARKER} appears in the body."})
    client.post("/_test/text", json={"text": ""})
    client.get("/_test/unexpected")
    client.get("/api/v1/health")

    contents = _log_contents()

    assert contents.count("request method=") > before
    assert TEXT_MARKER not in contents
    assert "appears in the body" not in contents
    assert EXCEPTION_MARKER not in contents


def test_log_lines_carry_status_duration_and_code(
    app_with_probes: FastAPI, client_factory
) -> None:
    client = client_factory(raise_server_exceptions=False)
    client.get("/api/v1/health")
    client.get("/_test/conflict")

    contents = _log_contents()

    assert "path=/api/v1/health status=200 duration_ms=" in contents
    assert "status=409 code=CONFLICT" in contents


def test_log_file_is_size_limited() -> None:
    """Rotation is configured, so one run cannot grow the log without bound."""
    logger = configure_logging(settings.log_dir)
    rotator = next(
        handler
        for handler in logger.handlers
        if isinstance(handler, RotatingFileHandler)
    )

    assert rotator.maxBytes == MAX_BYTES
    assert rotator.backupCount == BACKUP_COUNT
    assert rotator.baseFilename.endswith(LOG_FILENAME)
