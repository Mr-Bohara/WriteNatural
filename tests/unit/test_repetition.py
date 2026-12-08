"""Repetition tests: adjacent, nearby window, stop words, sentence openings."""

from __future__ import annotations

from app.core.repetition import (
    STOP_WORDS,
    adjacent_word_findings,
    nearby_word_findings,
    sentence_opening_findings,
)
from app.core.tokenizer import tokenize


def test_adjacent_repeated_word_is_flagged_with_span_and_suggestion() -> None:
    text = "The the cat sat."
    findings = adjacent_word_findings(tokenize(text))

    assert len(findings) == 1
    finding = findings[0]
    assert finding.rule_id == "repetition.adjacent_word"
    assert (finding.start, finding.end) == (0, 7)
    assert finding.snippet == "The the"
    assert finding.suggestion == "The"
    assert '"The" is repeated' in finding.message


def test_adjacent_repeat_is_case_insensitive() -> None:
    findings = adjacent_word_findings(tokenize("It was Very very nice."))
    assert len(findings) == 1
    assert findings[0].snippet == "Very very"


def test_adjacent_numbers_are_not_reported_as_prose_repetition() -> None:
    assert adjacent_word_findings(tokenize("We counted 5 5 times.")) == []


def test_nearby_repeat_inside_window_is_flagged() -> None:
    text = "Alpha beta gamma alpha delta."
    findings = nearby_word_findings(tokenize(text), window=20)

    assert len(findings) == 1
    finding = findings[0]
    assert finding.rule_id == "repetition.nearby_word"
    assert finding.snippet == "alpha"
    assert text[finding.start : finding.end] == "alpha"
    assert "3 words earlier" in finding.message


def test_nearby_repeat_outside_window_is_ignored() -> None:
    text = "Alpha one two three four five alpha."
    assert nearby_word_findings(tokenize(text), window=4) == []


def test_stop_words_are_excluded_from_nearby_rule() -> None:
    text = "The cat sat on the mat."
    assert nearby_word_findings(tokenize(text), window=20) == []
    assert "the" in STOP_WORDS


def test_adjacent_repeat_is_not_duplicated_by_nearby_rule() -> None:
    findings = nearby_word_findings(tokenize("The the cat sat."), window=20)
    assert findings == []


def test_repeated_sentence_openings_flagged_for_three_sentences() -> None:
    text = "The cat ran. The cat slept. The cat ate."
    findings = sentence_opening_findings(
        tokenize(text).sentences, opening_words=2, min_consecutive=3
    )

    assert len(findings) == 1
    finding = findings[0]
    assert finding.rule_id == "repetition.sentence_opening"
    assert finding.snippet == "The cat"
    assert (finding.start, finding.end) == (0, 7)


def test_two_same_openings_are_not_flagged() -> None:
    text = "The cat ran. The cat slept. A dog barked."
    assert (
        sentence_opening_findings(
            tokenize(text).sentences, opening_words=2, min_consecutive=3
        )
        == []
    )


def test_different_openings_are_not_flagged() -> None:
    text = "The cat ran. A dog slept. Some birds sang."
    assert (
        sentence_opening_findings(
            tokenize(text).sentences, opening_words=2, min_consecutive=3
        )
        == []
    )


def test_openings_are_case_insensitive() -> None:
    text = "The cat ran. the cat slept. THE CAT ate."
    assert (
        len(
            sentence_opening_findings(
                tokenize(text).sentences, opening_words=2, min_consecutive=3
            )
        )
        == 1
    )
