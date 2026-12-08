"""Rewrite orchestration: candidates -> guarded, non-overlapping suggestions.

Pipeline (all offsets are DEC-021 code points):

1. Tokenize the text and detect protected spans once
   (``app.core.protected``).
2. **Sentence guard.** A sentence that contains any protected span is not
   offered for rewriting, even outside the candidate's own range. This is the
   conservative reading of FR-031: a short rewrite window inside a sentence
   that also carries a number, date, name, quotation, URL, code or technical
   term is left unchanged and reported in ``unchanged_sentences``.
3. Run every rule; a rule that raises is listed in ``dropped_suggestions`` with
   reason ``rule_error`` and never blocks the others (NFR-005).
4. Drop candidates with an invalid span or an intersecting protected span.
5. Resolve overlaps by confidence (high > medium > low); the loser is listed
   with reason ``overlap``. Accepted suggestions therefore never overlap.
6. Attach warnings from :mod:`app.core.safety_checks`; ``meaning_risk`` is true
   exactly when at least one warning fired.

The result is suggestions only. Nothing here changes the submitted text
(DEC-009); applying accepted suggestions happens in the rewrite service.
"""

from __future__ import annotations

import bisect
from collections.abc import Sequence
from dataclasses import dataclass, field

from app.core.protected import (
    ProtectedSpan,
    find_protected_spans,
    overlaps,
    spans_overlap,
)
from app.core.safety_checks import Warning, evaluate_suggestion
from app.core.tokenizer import TokenizedText, tokenize
from app.rules.rewrite_rules import (
    CONFIDENCE_RANK,
    RegisteredRewriteRule,
    RewriteCandidate,
    RewriteContext,
    RewriteThresholds,
    build_default_rewrite_rules,
)


@dataclass(frozen=True)
class Suggestion:
    """One accepted, non-overlapping rewrite suggestion."""

    id: str
    rule_id: str
    start: int
    end: int
    original: str
    replacement: str
    explanation: str
    confidence: str
    meaning_risk: bool
    warnings: tuple[Warning, ...]


@dataclass(frozen=True)
class UnchangedSentence:
    """A sentence deliberately left unchanged, with the reason."""

    start: int
    end: int
    reason: str


@dataclass(frozen=True)
class DroppedSuggestion:
    """A candidate that was not offered, with the rule that produced it."""

    rule_id: str
    reason: str


@dataclass(frozen=True)
class RewriteResult:
    """Everything the rewrite endpoint needs, in core terms."""

    suggestions: tuple[Suggestion, ...]
    unchanged_sentences: tuple[UnchangedSentence, ...]
    protected_spans: tuple[ProtectedSpan, ...]
    dropped_suggestions: tuple[DroppedSuggestion, ...]
    processing_ms: int = 0


@dataclass
class _Tally:
    """Mutable collection used while the pipeline runs."""

    unchanged: dict[int, str] = field(default_factory=dict)
    dropped: list[DroppedSuggestion] = field(default_factory=list)


def _sentence_index(starts: Sequence[int], position: int) -> int | None:
    """Return the index of the sentence containing ``position``."""
    if not starts:
        return None
    index = bisect.bisect_right(starts, position) - 1
    return index if index >= 0 else None


def _guarded_sentences(
    tokens: TokenizedText, protected_spans: Sequence[ProtectedSpan]
) -> dict[int, str]:
    """Map each sentence index that contains protected content to a reason."""
    reasons: dict[int, str] = {}
    for index, sentence in enumerate(tokens.sentences):
        kinds = sorted(
            {
                span.kind
                for span in protected_spans
                if spans_overlap(sentence.start, sentence.end, span.start, span.end)
            }
        )
        if kinds:
            reasons[index] = (
                "Left unchanged: protected content ("
                + ", ".join(kinds)
                + ") in this sentence."
            )
    return reasons


def _candidate_is_valid(text: str, candidate: RewriteCandidate) -> bool:
    return (
        0 <= candidate.start < candidate.end <= len(text)
        and text[candidate.start : candidate.end] == candidate.original
    )


def _resolve_overlaps(
    candidates: Sequence[RewriteCandidate], tally: _Tally
) -> list[RewriteCandidate]:
    """Keep the higher-confidence candidate wherever two overlap."""
    ordered = sorted(
        candidates,
        key=lambda candidate: (
            -CONFIDENCE_RANK[candidate.confidence],
            candidate.start,
            -(candidate.end - candidate.start),
            candidate.rule_id,
        ),
    )

    accepted: list[RewriteCandidate] = []
    for candidate in ordered:
        if any(
            spans_overlap(candidate.start, candidate.end, kept.start, kept.end)
            for kept in accepted
        ):
            tally.dropped.append(
                DroppedSuggestion(rule_id=candidate.rule_id, reason="overlap")
            )
            continue
        accepted.append(candidate)

    accepted.sort(key=lambda candidate: (candidate.start, candidate.end, candidate.rule_id))
    return accepted


def generate_suggestions(
    text: str,
    *,
    user_terms: Sequence[str] = (),
    strength: str = "light",
    thresholds: RewriteThresholds | None = None,
    rules: Sequence[RegisteredRewriteRule] | None = None,
) -> RewriteResult:
    """Run the rewrite rules over ``text`` and return safe suggestions."""
    tokens = tokenize(text)
    protected = tuple(find_protected_spans(text, tuple(user_terms)))
    guarded = _guarded_sentences(tokens, protected)
    tally = _Tally()
    candidates: list[RewriteCandidate] = []

    context = RewriteContext(
        text=text,
        tokens=tokens,
        protected_spans=protected,
        strength=strength,
        thresholds=thresholds or RewriteThresholds(),
    )
    active_rules = tuple(rules) if rules is not None else build_default_rewrite_rules()

    for rule in active_rules:
        try:
            produced = list(rule.function(context))
        except Exception:
            # Isolation is the point: the failure is reported by rule id only.
            tally.dropped.append(
                DroppedSuggestion(rule_id=rule.rule_id, reason="rule_error")
            )
            continue
        candidates.extend(produced)

    sentence_starts = [sentence.start for sentence in tokens.sentences]
    eligible: list[RewriteCandidate] = []
    seen: set[tuple[str, int, int, str]] = set()

    for candidate in candidates:
        if not _candidate_is_valid(text, candidate):
            tally.dropped.append(
                DroppedSuggestion(rule_id=candidate.rule_id, reason="invalid_span")
            )
            continue

        key = (
            candidate.rule_id,
            candidate.start,
            candidate.end,
            candidate.replacement,
        )
        if key in seen:
            continue
        seen.add(key)

        index = _sentence_index(sentence_starts, candidate.start)
        if index is not None and index in guarded:
            tally.unchanged.setdefault(index, guarded[index])
            tally.dropped.append(
                DroppedSuggestion(rule_id=candidate.rule_id, reason="protected")
            )
            continue
        if overlaps(protected, candidate.start, candidate.end):
            tally.dropped.append(
                DroppedSuggestion(rule_id=candidate.rule_id, reason="protected")
            )
            continue

        eligible.append(candidate)

    resolved = _resolve_overlaps(eligible, tally)

    suggestions: list[Suggestion] = []
    for index, candidate in enumerate(resolved, start=1):
        warnings = evaluate_suggestion(
            text,
            candidate.start,
            candidate.end,
            candidate.replacement,
            confidence=candidate.confidence,
            protected_spans=protected,
        )
        suggestions.append(
            Suggestion(
                id=f"s_{index:03d}",
                rule_id=candidate.rule_id,
                start=candidate.start,
                end=candidate.end,
                original=candidate.original,
                replacement=candidate.replacement,
                explanation=candidate.explanation,
                confidence=candidate.confidence,
                meaning_risk=bool(warnings),
                warnings=warnings,
            )
        )

    unchanged = tuple(
        UnchangedSentence(start=tokens.sentences[index].start, end=tokens.sentences[index].end, reason=reason)
        for index, reason in sorted(tally.unchanged.items())
    )

    return RewriteResult(
        suggestions=tuple(suggestions),
        unchanged_sentences=unchanged,
        protected_spans=protected,
        dropped_suggestions=tuple(tally.dropped),
    )
