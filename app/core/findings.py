"""The shared finding shape produced by every analysis rule.

Ids are assigned by the service (``f_001`` …), so a rule stays deterministic
and has no global counters. ``suggestion`` is ``None`` when the rule only
reports a problem (for example a long sentence); it must never contain user
text that was not already part of the finding's own span.
"""

from __future__ import annotations

from dataclasses import dataclass

# Bounds are checked in the registry (app/core/registry.py).
CATEGORIES = frozenset(
    {"grammar", "repetition", "structure", "readability", "vocabulary", "style"}
)
SEVERITIES = frozenset({"info", "warning", "error"})


@dataclass(frozen=True)
class Finding:
    """One analysis result, positioned with DEC-021 code-point offsets."""

    rule_id: str
    category: str
    severity: str
    start: int
    end: int
    snippet: str
    message: str
    suggestion: str | None = None

    def __post_init__(self) -> None:
        if self.category not in CATEGORIES:
            raise ValueError(f"Unknown finding category: {self.category}")
        if self.severity not in SEVERITIES:
            raise ValueError(f"Unknown finding severity: {self.severity}")
