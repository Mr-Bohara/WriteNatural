"""Rewrite use-cases: produce suggestions, and apply accepted ones (FR-030–FR-033).

``rewrite_text`` copies the approved thresholds from configuration into the core
value object and times the call. ``apply_suggestions`` is the only place that
builds the final text: it applies accepted edits from the end of the text to the
start so earlier offsets stay valid, skips stale or overlapping edits, and
returns the original string untouched when nothing is applied (FR-044).

Everything here is pure: no I/O, no persistence, no logging of user text.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from time import perf_counter

from app.config import Settings, settings
from app.core.rewriter import RewriteResult, generate_suggestions
from app.rules.rewrite_rules import RewriteThresholds, build_default_rewrite_rules


@dataclass(frozen=True)
class AcceptedSuggestion:
    """One suggestion the client asked to apply.

    ``original`` is optional (API_CONTRACT.md section 3.4 as documented omits
    it). When the client supplies it, the service verifies the text still
    matches at the offsets and skips the suggestion as stale otherwise.
    """

    id: str
    start: int
    end: int
    replacement: str
    original: str | None = None


@dataclass(frozen=True)
class ApplyResult:
    """The final text plus which suggestions were applied or skipped."""

    text: str
    applied: tuple[str, ...]
    skipped: tuple[str, ...]


def rewrite_thresholds(config: Settings) -> RewriteThresholds:
    """Copy the approved rewrite thresholds into the core value object."""
    return RewriteThresholds(
        long_sentence_words=config.long_sentence_words,
        min_clause_words=config.rewrite_min_clause_words,
        repeated_opening_words=config.repeated_opening_words,
        repeated_opening_min_sentences=config.repeated_opening_min_sentences,
    )


def rewrite_text(
    text: str,
    *,
    user_terms: Sequence[str] = (),
    strength: str = "light",
    config: Settings = settings,
) -> RewriteResult:
    """Return suggestions for ``text`` with timing."""
    started = perf_counter()
    result = generate_suggestions(
        text,
        user_terms=tuple(user_terms),
        strength=strength,
        thresholds=rewrite_thresholds(config),
        rules=build_default_rewrite_rules(),
    )
    processing_ms = max(0, round((perf_counter() - started) * 1000))
    return replace(result, processing_ms=processing_ms)


def _index_suggestions(
    suggestions: Iterable[AcceptedSuggestion],
) -> dict[str, AcceptedSuggestion]:
    by_id: dict[str, AcceptedSuggestion] = {}
    for suggestion in suggestions:
        by_id.setdefault(suggestion.id, suggestion)
    return by_id


def apply_suggestions(
    text: str,
    suggestions: Iterable[AcceptedSuggestion],
    accepted_ids: Iterable[str],
) -> ApplyResult:
    """Build the final text from ``text`` and the accepted suggestions.

    A suggestion is skipped when its id is unknown, its span is outside the
    text, the supplied ``original`` no longer matches, or it overlaps an
    already accepted edit. With no accepted suggestions the returned text is
    the input string itself, character for character.
    """
    by_id = _index_suggestions(suggestions)
    skipped: list[str] = []
    requested: list[AcceptedSuggestion] = []
    requested_ids: set[str] = set()

    for suggestion_id in accepted_ids:
        if suggestion_id in requested_ids:
            continue  # the same id repeated in the request is not an error
        requested_ids.add(suggestion_id)
        suggestion = by_id.get(suggestion_id)
        if suggestion is None:
            skipped.append(suggestion_id)
            continue
        requested.append(suggestion)

    kept: list[AcceptedSuggestion] = []
    for suggestion in sorted(requested, key=lambda item: (item.start, item.end, item.id)):
        if not 0 <= suggestion.start < suggestion.end <= len(text):
            skipped.append(suggestion.id)
            continue
        if (
            suggestion.original is not None
            and text[suggestion.start : suggestion.end] != suggestion.original
        ):
            skipped.append(suggestion.id)
            continue
        if any(
            suggestion.start < other.end and other.start < suggestion.end
            for other in kept
        ):
            skipped.append(suggestion.id)
            continue
        kept.append(suggestion)

    final_text = text
    for suggestion in sorted(kept, key=lambda item: item.start, reverse=True):
        final_text = (
            final_text[: suggestion.start]
            + suggestion.replacement
            + final_text[suggestion.end :]
        )

    return ApplyResult(
        text=final_text,
        applied=tuple(item.id for item in kept),
        skipped=tuple(skipped),
    )
