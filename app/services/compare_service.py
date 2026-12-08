"""Compare use-case: word-level diff plus cheap meaning checks (FR-040)."""

from __future__ import annotations

from app.core.diff import DiffResult, compare_texts


def compare_documents(original: str, revised: str) -> DiffResult:
    """Return the word-level diff and meaning checks for one revision."""
    return compare_texts(original, revised)
