"""Protected spans that no analysis or rewrite may alter (FR-031, C4).

One implementation is shared by analysis now and by rewriting in build step 4,
so a protected number, date, name or quoted passage cannot be treated
differently by two code paths.

Detected kinds, in priority order (an earlier kind wins an overlap):

``code`` (backtick span), ``email``, ``url``, ``quoted`` (double or curly
single quotes), user ``term``, ``date``/``time``, ``number``, ``camelcase``
(FastAPI, iPhone, SQLite) and ``allcaps`` (HTTP, OK).

Heuristics are intentionally conservative and documented as incomplete
(REQUIREMENTS.md section 4): a name not in the user list and not in CamelCase
or ALL-CAPS form can be missed. ``find_protected_spans`` returns
non-overlapping spans in document order.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

_MONTHS = (
    "January|February|March|April|May|June|July|August|September|October|"
    "November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
)

_CODE_PATTERN = re.compile(r"`[^`\n]+`")
_EMAIL_PATTERN = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+(?![\w-])")
_URL_PATTERN = re.compile(
    r"(?<![\w@])(?:https?://|www\.)[^\s<>\"'`]*[^\s<>\"'`.,;:!?)]"
)
_QUOTED_PATTERN = re.compile(r"\"[^\"\n]+\"|“[^”\n]+”|‘[^’\n]+’")

_DATE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)"),
    re.compile(r"(?<!\d)\d{1,2}/\d{1,2}/\d{2,4}(?!\d)"),
    re.compile(
        rf"\b(?:{_MONTHS})\.?\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?\b",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\b\d{{1,2}}\s+(?:{_MONTHS})\.?(?:\s+\d{{4}})?\b", re.IGNORECASE
    ),
    re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?(?:\s*[ap]\.?m\.?)?\b", re.IGNORECASE),
    re.compile(r"\b\d{1,2}\s*[ap]\.?m\.?\b", re.IGNORECASE),
)

_NUMBER_PATTERN = re.compile(
    r"(?<!\w)(?:[$€£]\s?)?\d[\d,]*(?:\.\d+)?%?(?!\w)"
)

# A lowercase letter immediately followed by an uppercase one, or multi-capital
# prefixes such as "SQLite" (a single all-caps word).
_CAMELCASE_PATTERN = re.compile(r"(?<!\w)[A-Za-z]*[a-z][A-Z][A-Za-z]*(?!\w)")
_CAMELCASE_PREFIX_PATTERN = re.compile(r"(?<!\w)[A-Z]{2,}[a-z][A-Za-z]*(?!\w)")
_ALLCAPS_PATTERN = re.compile(r"(?<!\w)[A-Z]{2,}(?!\w)")


@dataclass(frozen=True)
class ProtectedSpan:
    """A half-open span that must not be modified, with the matching kind."""

    start: int
    end: int
    kind: str


def spans_overlap(
    first_start: int, first_end: int, second_start: int, second_end: int
) -> bool:
    """Return whether two half-open spans share at least one character."""
    return first_start < second_end and second_start < first_end


def overlaps(spans: Sequence[ProtectedSpan], start: int, end: int) -> bool:
    """Return whether ``[start, end)`` touches any protected span."""
    return any(spans_overlap(start, end, span.start, span.end) for span in spans)


def protected_span_at(
    spans: Sequence[ProtectedSpan], position: int
) -> ProtectedSpan | None:
    """Return the protected span containing ``position``, if any."""
    for span in spans:
        if span.start <= position < span.end:
            return span
    return None


def _user_term_patterns(terms: Iterable[str]) -> list[tuple[str, re.Pattern[str]]]:
    patterns: list[tuple[str, re.Pattern[str]]] = []
    for term in terms:
        if not term or not term.strip():
            continue
        patterns.append(
            ("term", re.compile(rf"(?<!\w){re.escape(term)}(?!\w)"))
        )
    return patterns


def find_protected_spans(
    text: str, user_terms: Iterable[str] = ()
) -> list[ProtectedSpan]:
    """Return non-overlapping protected spans in document order."""
    if not text:
        return []

    patterns: list[tuple[str, re.Pattern[str]]] = [
        ("code", _CODE_PATTERN),
        ("email", _EMAIL_PATTERN),
        ("url", _URL_PATTERN),
        ("quoted", _QUOTED_PATTERN),
        *_user_term_patterns(user_terms),
        *(("date", pattern) for pattern in _DATE_PATTERNS),
        ("number", _NUMBER_PATTERN),
        ("camelcase", _CAMELCASE_PATTERN),
        ("camelcase", _CAMELCASE_PREFIX_PATTERN),
        ("allcaps", _ALLCAPS_PATTERN),
    ]

    spans: list[ProtectedSpan] = []
    for kind, pattern in patterns:
        for match in pattern.finditer(text):
            start, end = match.span()
            if start == end or overlaps(spans, start, end):
                continue
            spans.append(ProtectedSpan(start=start, end=end, kind=kind))

    spans.sort(key=lambda span: (span.start, span.end))
    return spans
