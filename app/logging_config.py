"""Local, size-limited logging that never records user text.

Allowed fields (SECURITY_PRIVACY.md section 4.5): timestamps, endpoint names,
status codes, durations, error codes, and length counts. Forbidden: document
text, titles, protected terms, and user-supplied file names.

The log stays inside `data/logs/`, which is excluded from version control.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER_NAME = "writenatural"
LOG_FILENAME = "writenatural.log"
MAX_BYTES = 1_000_000  # 1 MB per file
BACKUP_COUNT = 3

_LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"


def configure_logging(log_dir: Path) -> logging.Logger:
    """Configure the application logger once and return it.

    Calling this more than once is safe: handlers are only attached the first
    time, so a reload or repeated `create_app()` cannot duplicate log lines.
    """
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if logger.handlers:
        return logger

    log_dir.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        log_dir / LOG_FILENAME,
        maxBytes=MAX_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    logger.addHandler(handler)
    return logger
