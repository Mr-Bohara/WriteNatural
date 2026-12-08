"""Central configuration for WriteNatural.

Every tunable value lives here so it can be reviewed in one place
(ARCHITECTURE.md section 8). Changing a value that affects output is a
"significant change" (AI_WORKFLOW.md section 4.1) and needs approval.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    """Immutable application settings with the documented defaults."""

    app_name: str = "WriteNatural"
    version: str = "0.1.0"

    # Server: loopback only, never 0.0.0.0 (PROJECT_RULES.md B9).
    host: str = "127.0.0.1"
    port: int = 8000

    # Text limits (API_CONTRACT.md section 1).
    max_words: int = 50_000
    max_chars: int = 500_000
    chunk_words: int = 2_000

    # Rule thresholds.
    long_sentence_words: int = 30
    repetition_window: int = 20
    repeated_opening_words: int = 2
    repeated_opening_min_sentences: int = 3
    # A run-on candidate is at least this long and has this many clause markers
    # (conjunctions, commas, semicolons). Labeled "possible" (FR-014).
    run_on_words: int = 40
    run_on_min_clauses: int = 4

    # Rewriter (build step 4, DEC-041): both sides of a sentence split must
    # contain at least this many words before the split is offered.
    rewrite_min_clause_words: int = 8
    # Largest user protected-terms list accepted by POST /api/v1/rewrite.
    rewrite_max_protected_terms: int = 200

    # Largest raw request body accepted before parsing (K-7). The character
    # limit above can reach about 2 MB in UTF-8; this leaves room for JSON.
    max_body_bytes: int = 4_000_000

    # Frontend timing and server timeout (504 TIMEOUT, DEC-024).
    debounce_ms: int = 600
    request_timeout_s: int = 60

    # Local storage. Both stay inside the project and are git-ignored.
    db_path: Path = PROJECT_ROOT / "data" / "writenatural.db"
    log_dir: Path = PROJECT_ROOT / "data" / "logs"


settings = Settings()
