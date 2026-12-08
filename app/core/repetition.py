"""Repetition detectors (FR-012, FR-013).

Three independent rules, each registered separately so a failure in one cannot
hide the others (NFR-005):

* ``repetition.adjacent_word`` — "the the".
* ``repetition.nearby_word`` — a non-stop word repeated within the configured
  window (default 20 words), ignoring adjacent duplicates.
* ``repetition.sentence_opening`` — the same first two words in three or more
  consecutive sentences.

Stop words are excluded only from the nearby rule: "the the" is still a real
typo and must be reported. Spans follow DEC-021; messages quote the word, which
is by definition already visible in the span.
"""

from __future__ import annotations

from app.core.findings import Finding
from app.core.tokenizer import Sentence, TokenizedText, Word

# Function words that carry little information; repeating them is normal.
STOP_WORDS = frozenset(
    """
    a an the and or but if while when where who whom whose which that this these
    those it its it's is am are was were be been being have has had do does did
    of to in on at by for with from as so than then there here not no yes you
    your we our they their he she his her him i me my mine ours i'm you're we're
    they're can could would should will shall may might must very just too also
    only even still yet already about above after again against all any both each
    few more most other some such own same through under until up down out off
    over into onto out
    """.split()
)

MIN_NEARBY_WORD_LENGTH = 3


def _is_reportable_word(word: Word) -> bool:
    """Words made only of digits or punctuation are not prose repetition."""
    return any(character.isalpha() for character in word.text)


def adjacent_word_findings(tokens: TokenizedText) -> list[Finding]:
    """Flag two identical words next to each other, ignoring case."""
    findings: list[Finding] = []
    words = tokens.words

    for first, second in zip(words, words[1:]):
        if not _is_reportable_word(first):
            continue
        if first.text.casefold() != second.text.casefold():
            continue
        findings.append(
            Finding(
                rule_id="repetition.adjacent_word",
                category="repetition",
                severity="warning",
                start=first.start,
                end=second.end,
                snippet=tokens.text[first.start : second.end],
                message=f'The word "{first.text}" is repeated.',
                suggestion=first.text,
            )
        )

    return findings


def nearby_word_findings(tokens: TokenizedText, window: int) -> list[Finding]:
    """Flag a non-stop word repeated within ``window`` words of its last use."""
    findings: list[Finding] = []
    last_seen: dict[str, int] = {}

    for index, word in enumerate(tokens.words):
        key = word.text.casefold()
        previous = last_seen.get(key)
        last_seen[key] = index

        if previous is None or not _is_reportable_word(word):
            continue
        distance = index - previous
        if distance <= 1 or distance > window:
            continue
        if key in STOP_WORDS or len(key) < MIN_NEARBY_WORD_LENGTH:
            continue

        findings.append(
            Finding(
                rule_id="repetition.nearby_word",
                category="repetition",
                severity="info",
                start=word.start,
                end=word.end,
                snippet=tokens.text[word.start : word.end],
                message=(
                    f'The word "{word.text}" also appeared {distance} words earlier; '
                    "consider a synonym."
                ),
            )
        )

    return findings


def sentence_opening_runs(
    sentences: tuple[Sentence, ...] | list[Sentence],
    opening_words: int,
    min_consecutive: int,
) -> list[list[Sentence]]:
    """Return runs of ``min_consecutive`` sentences that start with the same words.

    Shared by the analyzer's repetition finding and by the build-step-4
    ``rewrite.vary_opening`` rule, so both use one definition of a repeated
    opening (PROJECT_RULES rule 6).
    """
    runs: list[list[Sentence]] = []
    if min_consecutive < 2 or opening_words < 1:
        return runs

    def opening(sentence: Sentence) -> tuple[str, ...]:
        return tuple(word.text.casefold() for word in sentence.words[:opening_words])

    current: list[Sentence] = []

    for sentence in sentences:
        if not sentence.words:
            continue
        if current and opening(sentence) == opening(current[0]):
            current.append(sentence)
        else:
            if current:
                runs.append(current)
            current = [sentence]
    if current:
        runs.append(current)

    return [run for run in runs if len(run) >= min_consecutive]


def sentence_opening_findings(
    sentences: tuple[Sentence, ...] | list[Sentence],
    opening_words: int,
    min_consecutive: int,
) -> list[Finding]:
    """Flag runs of ``min_consecutive`` sentences that start with the same words."""
    findings: list[Finding] = []

    for run in sentence_opening_runs(sentences, opening_words, min_consecutive):
        if len(run) < min_consecutive:
            continue
        first = run[0]
        opening_text = " ".join(word.text for word in first.words[:opening_words])
        last_opening_word = first.words[min(opening_words, len(first.words)) - 1]
        findings.append(
            Finding(
                rule_id="repetition.sentence_opening",
                category="repetition",
                severity="info",
                start=first.words[0].start,
                end=last_opening_word.end,
                snippet=opening_text,
                message=(
                    f"{len(run)} consecutive sentences start with "
                    f'"{opening_text}".'
                ),
            )
        )

    return findings


def analyze(
    tokens: TokenizedText,
    window: int,
    opening_words: int = 2,
    min_consecutive: int = 3,
) -> list[Finding]:
    """Run all three repetition rules, ordered by position."""
    findings = [
        *adjacent_word_findings(tokens),
        *nearby_word_findings(tokens, window),
        *sentence_opening_findings(tokens.sentences, opening_words, min_consecutive),
    ]
    return sorted(findings, key=lambda finding: (finding.start, finding.end, finding.rule_id))
