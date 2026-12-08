"""Structure tests: long sentences and possible run-ons (FR-014)."""

from __future__ import annotations

from app.core.structure import (
    analyze,
    long_sentence_findings,
    run_on_findings,
)
from app.core.tokenizer import tokenize

LONG_WORDS = 30


def build_sentence(words: int, *, commas: int = 0, connectors: int = 0) -> str:
    """Build a deterministic sentence with a controlled word count."""
    pieces = ["word"] * words
    if connectors:
        pieces[3] = "and"
    if connectors > 1:
        pieces[9] = "but"
    if connectors > 2:
        pieces[15] = "because"
    if connectors > 3:
        pieces[21] = "although"
    sentence = " ".join(pieces) + "."
    if commas:
        # Replace spaces with commas at spread-out positions; word count is
        # unchanged because the tokenizer still sees the same words.
        chars = list(sentence)
        step = max(8, len(chars) // (commas + 1))
        inserted = 0
        for index in range(len(chars) - 1, -1, -1):
            if chars[index] == " " and inserted < commas:
                chars[index] = ","
                inserted += 1
        sentence = "".join(chars)
    return sentence


def test_sentence_above_threshold_is_long() -> None:
    tokens = tokenize(build_sentence(LONG_WORDS + 1))
    findings = long_sentence_findings(tokens, long_sentence_words=LONG_WORDS)

    assert len(findings) == 1
    assert findings[0].rule_id == "structure.long_sentence"
    assert "31 words long" in findings[0].message


def test_sentence_at_threshold_is_not_long() -> None:
    tokens = tokenize(build_sentence(LONG_WORDS))
    assert long_sentence_findings(tokens, long_sentence_words=LONG_WORDS) == []


def test_run_on_candidate_needs_length_and_clause_markers() -> None:
    tokens = tokenize(build_sentence(45, commas=2, connectors=3))
    findings = run_on_findings(tokens, run_on_words=40, run_on_min_clauses=4)

    assert len(findings) == 1
    assert findings[0].rule_id == "structure.run_on"
    assert "may be a run-on" in findings[0].message


def test_short_sentence_with_many_commas_is_not_a_run_on() -> None:
    tokens = tokenize(build_sentence(20, commas=4, connectors=2))
    assert run_on_findings(tokens, run_on_words=40, run_on_min_clauses=4) == []


def test_long_sentence_without_clauses_is_not_a_run_on() -> None:
    tokens = tokenize(build_sentence(60))
    assert run_on_findings(tokens, run_on_words=40, run_on_min_clauses=4) == []


def test_run_on_suppresses_duplicate_long_sentence_finding() -> None:
    tokens = tokenize(build_sentence(45, commas=2, connectors=3))
    findings = analyze(
        tokens,
        long_sentence_words=30,
        run_on_words=40,
        run_on_min_clauses=4,
    )

    assert [finding.rule_id for finding in findings] == ["structure.run_on"]


def test_clean_sentences_produce_no_structure_findings() -> None:
    tokens = tokenize("The cat sat on the mat. It was a good day.")
    assert analyze(tokens, 30, 40, 4) == []
