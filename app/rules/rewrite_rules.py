"""Conservative rewrite rules (FR-030): definitions and curated data only.

Three families, all deliberately narrow:

* ``rewrite.wordy_phrase`` — one-to-one phrase shortening from a reviewed
  list. Every entry replaces a phrase with a shorter phrase that carries the
  same relation; no entry touches a negation, a modal verb or a quantifier.
* ``rewrite.split_sentence`` — splits a sentence above the approved word
  guideline at a semicolon or at ``, and ``. Both clauses must already be long
  enough to stand alone, the first clause must be free of quotes and brackets,
  and the second clause must start with a letter so it can be capitalized.
  This rule only runs in the ``moderate`` strength.
* ``rewrite.vary_opening`` — the last sentence of a run of three or more
  sentences with the same opening gets a short trailing time/place phrase moved
  to the front. No word is added, removed or changed; only their order. It is
  marked low confidence, so every result carries the "low confidence" warning.

Rules never run inside a sentence that contains protected content: the
rewriter guards whole sentences before calling them here (FR-031). A rule
returns candidates with DEC-021 code-point offsets; overlap resolution,
protected-span filtering and meaning warnings belong to
:mod:`app.core.rewriter` and :mod:`app.core.safety_checks`.

List edits (adding a wordy phrase) are data changes and need no change in
``app/core``; they still need a test and a review.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TypeAlias

from app.core.protected import ProtectedSpan
from app.core.repetition import sentence_opening_runs
from app.core.tokenizer import Sentence, TokenizedText, split_words

CONFIDENCE_LEVELS = ("low", "medium", "high")
CONFIDENCE_RANK = {"low": 0, "medium": 1, "high": 2}


@dataclass(frozen=True)
class WordyPhrase:
    """One reviewed phrase replacement. All text is lowercase. (DEC-041)

    ``confidence`` is ``high`` for a pure shortening of the same phrase and
    ``medium`` where the replacement introduces an explicit logical connector
    (for example ``despite the fact that`` -> ``although``), because the
    connector is then judged by the meaning checks.
    """

    phrase: str
    replacement: str
    confidence: str


# Reviewed phrase list (DEC-041). Added to only with a test for the new entry.
WORDY_PHRASES: tuple[WordyPhrase, ...] = (
    WordyPhrase("in order to", "to", "high"),
    WordyPhrase("in order for", "for", "high"),
    WordyPhrase("at this point in time", "now", "high"),
    WordyPhrase("at the present time", "now", "high"),
    WordyPhrase("in the near future", "soon", "high"),
    WordyPhrase("at a later date", "later", "high"),
    WordyPhrase("on a daily basis", "daily", "high"),
    WordyPhrase("on a weekly basis", "weekly", "high"),
    WordyPhrase("on a monthly basis", "monthly", "high"),
    WordyPhrase("on a regular basis", "regularly", "high"),
    WordyPhrase("with regard to", "about", "high"),
    WordyPhrase("with respect to", "about", "medium"),
    WordyPhrase("in close proximity to", "near", "high"),
    WordyPhrase("in a timely manner", "promptly", "high"),
    WordyPhrase("prior to", "before", "high"),
    WordyPhrase("subsequent to", "after", "high"),
    WordyPhrase("with the exception of", "except for", "medium"),
    WordyPhrase("due to the fact that", "because", "medium"),
    WordyPhrase("despite the fact that", "although", "medium"),
    WordyPhrase("in spite of the fact that", "although", "medium"),
    WordyPhrase("in view of the fact that", "because", "medium"),
    WordyPhrase("for the simple reason that", "because", "medium"),
    WordyPhrase("in the event that", "if", "medium"),
)

# Separators the split rule may use, safest first. The text after the
# separator is kept verbatim apart from its first letter.
SPLIT_SEPARATORS: tuple[tuple[str, str], ...] = (
    ("; ", "high"),
    (", and ", "medium"),
)

# A trailing phrase this rule may move. Restricted to time and place
# prepositions so the moved phrase never changes what a verb applies to.
TRAILING_PHRASE_PREPOSITIONS = frozenset(
    {"in", "on", "at", "during", "after", "before", "under"}
)
MIN_TRAILING_PHRASE_WORDS = 2
MAX_TRAILING_PHRASE_WORDS = 5
MIN_REMAINING_WORDS = 4


@dataclass(frozen=True)
class RewriteThresholds:
    """Rule knobs copied from ``app.config.settings`` by the service."""

    long_sentence_words: int = 30
    min_clause_words: int = 8
    repeated_opening_words: int = 2
    repeated_opening_min_sentences: int = 3


@dataclass(frozen=True)
class RewriteContext:
    """Everything a rewrite rule may read. No I/O, no global state."""

    text: str
    tokens: TokenizedText
    protected_spans: tuple[ProtectedSpan, ...] = ()
    strength: str = "light"
    thresholds: RewriteThresholds = RewriteThresholds()


@dataclass(frozen=True)
class RewriteCandidate:
    """One proposed edit before overlap resolution and safety checks."""

    rule_id: str
    start: int
    end: int
    original: str
    replacement: str
    explanation: str
    confidence: str

    def __post_init__(self) -> None:
        if self.confidence not in CONFIDENCE_RANK:
            raise ValueError(f"Unknown confidence: {self.confidence}")


RewriteRule: TypeAlias = Callable[[RewriteContext], Sequence[RewriteCandidate]]


@dataclass(frozen=True)
class RegisteredRewriteRule:
    """One named rewrite rule function."""

    rule_id: str
    function: RewriteRule


def _capitalize_first(text: str) -> str:
    """Uppercase the first character when it is a lowercase letter."""
    if not text:
        return text
    first = text[0]
    return first.upper() + text[1:] if first.islower() else text


def _lowercase_first(text: str) -> str:
    """Lowercase the first character when the word is capitalized prose."""
    if not text:
        return text
    first = text[0]
    return first.lower() + text[1:] if first.isupper() else text


def _word_count(text: str) -> int:
    return len(split_words(text))


def wordy_phrase_candidates(context: RewriteContext) -> list[RewriteCandidate]:
    """Return a shortening candidate for every curated phrase occurrence."""
    candidates: list[RewriteCandidate] = []

    for sentence in context.tokens.sentences:
        for entry in WORDY_PHRASES:
            pattern = re.compile(
                rf"(?<!\w){re.escape(entry.phrase)}(?!\w)", re.IGNORECASE
            )
            for match in pattern.finditer(sentence.text):
                start = sentence.start + match.start()
                end = sentence.start + match.end()
                replacement = entry.replacement
                if match.start() == 0:
                    replacement = _capitalize_first(replacement)
                candidates.append(
                    RewriteCandidate(
                        rule_id="rewrite.wordy_phrase",
                        start=start,
                        end=end,
                        original=context.text[start:end],
                        replacement=replacement,
                        explanation=(
                            f'"{context.text[start:end]}" can usually be '
                            f'shortened to "{replacement}".'
                        ),
                        confidence=entry.confidence,
                    )
                )

    return candidates


def _split_point(
    context: RewriteContext, sentence: Sentence
) -> tuple[int, int, str, str] | None:
    """Choose the most balanced safe split of ``sentence``, if one exists.

    Returns ``(separator_start, second_clause_start, separator, confidence)``.
    """
    thresholds = context.thresholds
    best: tuple[int, int, str, str] | None = None
    best_balance: int | None = None

    for separator, confidence in SPLIT_SEPARATORS:
        for match in re.finditer(re.escape(separator), sentence.text):
            separator_start = sentence.start + match.start()
            second_start = sentence.start + match.end()
            first_text = context.text[sentence.start:separator_start]
            second_text = context.text[second_start:sentence.end]

            if any(character in first_text for character in "\"“('["):
                continue
            if not second_text or not second_text[0].isalpha():
                continue

            first_words = _word_count(first_text)
            second_words = _word_count(second_text)
            if (
                first_words < thresholds.min_clause_words
                or second_words < thresholds.min_clause_words
            ):
                continue

            balance = abs(first_words - second_words)
            if best_balance is None or balance < best_balance:
                best = (separator_start, second_start, separator, confidence)
                best_balance = balance

    return best


def split_sentence_candidates(context: RewriteContext) -> list[RewriteCandidate]:
    """Split an overlong sentence at a safe separator (moderate strength only)."""
    if context.strength != "moderate":
        return []

    candidates: list[RewriteCandidate] = []
    for sentence in context.tokens.sentences:
        if sentence.word_count <= context.thresholds.long_sentence_words:
            continue
        point = _split_point(context, sentence)
        if point is None:
            continue

        separator_start, second_start, separator, confidence = point
        second_text = context.text[second_start:sentence.end]
        replacement = ". " + _capitalize_first(second_text)
        candidates.append(
            RewriteCandidate(
                rule_id="rewrite.split_sentence",
                start=separator_start,
                end=sentence.end,
                original=context.text[separator_start:sentence.end],
                replacement=replacement,
                explanation=(
                    f"This sentence is over the "
                    f"{context.thresholds.long_sentence_words}-word guideline; "
                    f'splitting at "{separator.strip()}" keeps both clauses '
                    "intact."
                ),
                confidence=confidence,
            )
        )

    return candidates


def _movable_trailing_phrase(
    text: str, sentence: Sentence
) -> tuple[int, str, str] | None:
    """Return ``(phrase_start, phrase, terminal)`` for a movable trailing phrase."""
    body = text[sentence.start:sentence.end]
    terminal = ""
    while body and body[-1] in ".!?":
        terminal = body[-1] + terminal
        body = body[:-1]

    for match in re.finditer(r"\b(?:in|on|at|during|after|before|under)\b", body):
        phrase = body[match.start():]
        if any(character in phrase for character in ",;:()[]{}\"“”"):
            continue
        phrase_words = _word_count(phrase)
        if not MIN_TRAILING_PHRASE_WORDS <= phrase_words <= MAX_TRAILING_PHRASE_WORDS:
            continue
        if _word_count(body[: match.start()]) < MIN_REMAINING_WORDS:
            continue
        return sentence.start + match.start(), phrase, terminal

    return None


def repeated_opening_candidates(context: RewriteContext) -> list[RewriteCandidate]:
    """Vary the last sentence of a repeated opening by moving a trailing phrase."""
    thresholds = context.thresholds
    candidates: list[RewriteCandidate] = []

    runs = sentence_opening_runs(
        context.tokens.sentences,
        thresholds.repeated_opening_words,
        thresholds.repeated_opening_min_sentences,
    )
    for run in runs:
        sentence = run[-1]
        movable = _movable_trailing_phrase(context.text, sentence)
        if movable is None:
            continue

        phrase_start, phrase, terminal = movable
        remaining = context.text[sentence.start:phrase_start].rstrip()
        if not remaining:
            continue
        replacement = (
            _capitalize_first(phrase) + ", " + _lowercase_first(remaining) + terminal
        )
        candidates.append(
            RewriteCandidate(
                rule_id="rewrite.vary_opening",
                start=sentence.start,
                end=sentence.end,
                original=context.text[sentence.start:sentence.end],
                replacement=replacement,
                explanation=(
                    f"{len(run)} consecutive sentences start the same way; "
                    "moving a short phrase first varies the opening without "
                    "changing any word."
                ),
                # Reordering a modifier is the least certain operation here, so
                # the suggestion always carries the low-confidence warning.
                confidence="low",
            )
        )

    return candidates


def build_default_rewrite_rules() -> tuple[RegisteredRewriteRule, ...]:
    """Return every phase-4 rewrite rule exactly once."""
    return (
        RegisteredRewriteRule("rewrite.wordy_phrase", wordy_phrase_candidates),
        RegisteredRewriteRule("rewrite.split_sentence", split_sentence_candidates),
        RegisteredRewriteRule("rewrite.vary_opening", repeated_opening_candidates),
    )
