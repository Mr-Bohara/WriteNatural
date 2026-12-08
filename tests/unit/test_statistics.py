"""Statistics tests (FR-010)."""

from __future__ import annotations

from app.core.statistics import compute_statistics
from app.core.tokenizer import tokenize


def test_statistics_for_contract_example() -> None:
    text = "The the cat sat on the mat. It was very very nice."
    stats = compute_statistics(text)

    assert stats.characters == len(text)
    assert stats.words == 12
    assert stats.sentences == 2
    assert stats.paragraphs == 1
    assert stats.avg_words_per_sentence == 6.0


def test_statistics_counts_paragraphs_and_rounds_average() -> None:
    text = "One two.\n\nThree four five."
    stats = compute_statistics(text, tokenize(text))

    assert stats.words == 5
    assert stats.sentences == 2
    assert stats.paragraphs == 2
    assert stats.avg_words_per_sentence == 2.5


def test_statistics_of_empty_text() -> None:
    stats = compute_statistics("")
    assert stats.characters == 0
    assert stats.words == 0
    assert stats.sentences == 0
    assert stats.paragraphs == 0
    assert stats.avg_words_per_sentence == 0.0


def test_characters_count_whitespace_and_code_points() -> None:
    text = "Café 😀\n\nend"
    assert compute_statistics(text).characters == 11
