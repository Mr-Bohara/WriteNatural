"""Flesch Reading Ease and Flesch-Kincaid Grade Level (FR-011).

Both formulas use three counts: words, sentences and syllables. Words and
sentences come from the tokenizer; syllables come from an **explicit,
approximate** estimator implemented below (ARCHITECTURE.md TC-3). The method
note returned with every score states that approximation, so the UI never
presents these numbers as exact.

Syllable estimator rules (applied to the letters of one token):

1. Count groups of adjacent vowels (``a e i o u y``). "reading" -> 2.
2. If the word has no vowel group it counts as one syllable ("42", "myth" -> 1).
3. A final silent "e" is dropped when it follows a consonant, except in the
   syllabic "-le" ending ("make" -> 1, "simple" -> 2, "smile" -> 1 because the
   "l" follows a vowel).
4. Never return fewer than one syllable.

Known errors (documented, measured tolerance 0.1 on the score in tests):
"business", "every", "different" and many proper nouns are over-counted;
hyphenated compounds are counted per part by the tokenizer.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from app.core.tokenizer import TokenizedText, tokenize

METHOD_NOTE = (
    "Approximate: syllables are estimated from vowel groups (documented error "
    "about 10-15%), and the Flesch formulas are calibrated for general English "
    "prose, so short or technical passages are less reliable. Scores are not "
    "clamped to 0-100."
)

_VOWELS = frozenset("aeiouy")


@dataclass(frozen=True)
class ReadabilityScores:
    """The three fields required by API_CONTRACT.md section 3.2."""

    flesch_reading_ease: float
    flesch_kincaid_grade: float
    method_note: str = METHOD_NOTE


def estimate_syllables(word: str) -> int:
    """Estimate the syllable count of one word using the rules in the docstring."""
    letters = [character.lower() for character in word if character.isalpha()]
    if not letters:
        return 1

    groups = 0
    previous_was_vowel = False
    for character in letters:
        is_vowel = character in _VOWELS
        if is_vowel and not previous_was_vowel:
            groups += 1
        previous_was_vowel = is_vowel
    if groups == 0:
        groups = 1

    if len(letters) >= 3 and letters[-1] == "e":
        before_e = letters[-2]
        if before_e == "l":
            # Syllabic "-le" after a consonant keeps the "e"; "smile" does not.
            if len(letters) < 4 or letters[-3] in _VOWELS:
                groups -= 1
        elif before_e not in _VOWELS:
            groups -= 1

    return max(1, groups)


def count_syllables(words: Iterable[str]) -> int:
    """Sum the estimated syllables of ``words``."""
    return sum(estimate_syllables(word) for word in words)


def flesch_reading_ease(words: int, sentences: int, syllables: int) -> float:
    """Return the Flesch Reading Ease score (higher is easier)."""
    if words <= 0 or sentences <= 0:
        return 0.0
    return round(
        206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words), 1
    )


def flesch_kincaid_grade(words: int, sentences: int, syllables: int) -> float:
    """Return the Flesch-Kincaid Grade Level (US school year estimate)."""
    if words <= 0 or sentences <= 0:
        return 0.0
    return round(
        0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59, 1
    )


def compute_readability(
    text: str, tokens: TokenizedText | None = None
) -> ReadabilityScores:
    """Compute both scores for ``text``, reusing ``tokens`` when supplied."""
    if tokens is None:
        tokens = tokenize(text)

    words = tokens.word_count
    sentences = len(tokens.sentences)
    syllables = count_syllables(word.text for word in tokens.words)

    return ReadabilityScores(
        flesch_reading_ease=flesch_reading_ease(words, sentences, syllables),
        flesch_kincaid_grade=flesch_kincaid_grade(words, sentences, syllables),
    )
