"""Readability known-answer tests with hand calculations (TESTING_STRATEGY 5.5).

    FRE  = 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)
    FKGL = 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59

"The cat sat on the mat." — words 6, sentences 1, syllables 6:
    FRE  = 206.835 - 6.09 - 84.6 = 116.145
    FKGL = 2.34 + 11.8 - 15.59  = -1.45

"This is a simple sentence. It has two sentences." — words 9, sentences 2,
syllables 7 + 6 = 13:
    FRE  = 206.835 - 1.015 * 4.5 - 84.6 * (13 / 9)  = 80.1342
    FKGL = 0.39 * 4.5 + 11.8 * (13 / 9) - 15.59      = 3.2094

Tolerance: 0.1 absolute, covering one-decimal rounding of the output.
"""

from __future__ import annotations

import pytest

from app.core.readability import (
    METHOD_NOTE,
    compute_readability,
    count_syllables,
    estimate_syllables,
    flesch_kincaid_grade,
    flesch_reading_ease,
)

TOLERANCE = 0.1


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("the", 1),
        ("cat", 1),
        ("make", 1),
        ("smile", 1),
        ("value", 2),
        ("simple", 2),
        ("people", 2),
        ("reading", 2),
        ("sentence", 2),
        ("sentences", 3),
        ("42", 1),
        ("rhythm", 1),
    ],
)
def test_syllable_estimator_known_words(word: str, expected: int) -> None:
    assert estimate_syllables(word) == expected


def test_syllable_count_sums_words() -> None:
    assert count_syllables(["the", "cat", "sat"]) == 3


def test_readability_matches_hand_calculation_for_one_sentence() -> None:
    scores = compute_readability("The cat sat on the mat.")
    assert scores.flesch_reading_ease == pytest.approx(116.145, abs=TOLERANCE)
    assert scores.flesch_kincaid_grade == pytest.approx(-1.45, abs=TOLERANCE)
    assert scores.method_note == METHOD_NOTE


def test_readability_matches_hand_calculation_for_two_sentences() -> None:
    scores = compute_readability("This is a simple sentence. It has two sentences.")
    assert scores.flesch_reading_ease == pytest.approx(80.1342, abs=TOLERANCE)
    assert scores.flesch_kincaid_grade == pytest.approx(3.2094, abs=TOLERANCE)


def test_formula_functions_are_the_documented_formulas() -> None:
    # 100 words / 10 sentences / 150 syllables, rounded to one decimal:
    # FRE = 206.835 - 10.15 - 126.9 = 69.785 -> 69.8
    # FKGL = 3.9 + 17.7 - 15.59 = 6.01 -> 6.0
    assert flesch_reading_ease(100, 10, 150) == 69.8
    assert flesch_kincaid_grade(100, 10, 150) == 6.0


def test_readability_without_words_returns_zero() -> None:
    scores = compute_readability("")
    assert scores.flesch_reading_ease == 0.0
    assert scores.flesch_kincaid_grade == 0.0
