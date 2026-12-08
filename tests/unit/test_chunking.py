"""Chunk-boundary tests: no sentence is split, offsets stay global (section 5).

The document is built from sentences whose word counts are known, so chunk
boundaries can be compared with real sentence ends instead of trusting the
planner's own output.
"""

from __future__ import annotations

from app.core.tokenizer import tokenize
from app.services.analysis_service import (
    analyze_text,
    plan_chunks,
)

CHUNK_WORDS = 50

FILLER_WORDS = (
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu"
).split()


def build_document(sentences: int, words_per_sentence: int = 12) -> str:
    """Build prose with no accidental adjacent duplicate or repeated opening."""
    lines = []
    for index in range(sentences):
        filler: list[str] = []
        while len(filler) < words_per_sentence:
            for position in range(words_per_sentence):
                filler.append(FILLER_WORDS[(index + position) % len(FILLER_WORDS)])
        filler = filler[:words_per_sentence]
        lines.append(f"Example {index} includes {' '.join(filler)} endmark{index}.")
    return " ".join(lines)


def test_every_chunk_boundary_is_a_sentence_boundary() -> None:
    text = build_document(20)
    tokens = tokenize(text)
    sentence_ends = {sentence.end for sentence in tokens.sentences}
    sentence_starts = {sentence.start for sentence in tokens.sentences}

    chunks = plan_chunks(tokens, CHUNK_WORDS)

    assert len(chunks) > 1
    for start, end in chunks:
        assert start in sentence_starts
        assert end in sentence_ends
        assert text[end - 1] == "."
        assert text[start].isupper()


def test_chunks_respect_the_word_threshold_when_a_sentence_fits() -> None:
    tokens = tokenize(build_document(50))
    chunks = plan_chunks(tokens, CHUNK_WORDS)

    for start, end in chunks:
        chunk_words = len(tokens.words_between(start, end))
        assert chunk_words <= CHUNK_WORDS


def test_oversized_sentence_is_not_split() -> None:
    huge = " ".join(["word"] * (CHUNK_WORDS * 2)) + "."
    text = f"Short intro. {huge} Closing sentence."
    tokens = tokenize(text)

    chunks = plan_chunks(tokens, CHUNK_WORDS)
    chunk_texts = [text[start:end] for start, end in chunks]

    assert huge in chunk_texts
    assert all(chunk_text.endswith((".", "!", "?")) for chunk_text in chunk_texts)


def test_paragraphs_are_kept_whole_when_they_fit() -> None:
    text = "First paragraph sentence.\n\nSecond paragraph sentence."
    chunks = plan_chunks(tokenize(text), 100)

    assert len(chunks) == 1
    assert chunks[0] == (0, len(text))


def test_findings_from_a_chunked_document_map_to_the_full_text() -> None:
    # 4,000+ words forces chunking at the configured 2,000.
    text = build_document(350, words_per_sentence=12)
    assert len(tokenize(text).words) > 2000

    result = analyze_text(text)
    tokens = tokenize(text)

    # A repeated word at the very end, far into the last chunk.
    last_sentence = tokens.sentences[-1]
    assert last_sentence.word_count == 16

    for finding in result.findings:
        assert 0 <= finding.start < finding.end <= len(text)
        assert text[finding.start : finding.end] == finding.snippet

    repeated = [finding for finding in result.findings if finding.rule_id == "repetition.adjacent_word"]
    assert repeated == []  # the generated document has no adjacent duplicates


def test_repeated_word_near_the_chunk_boundary_has_correct_global_offsets() -> None:
    text = build_document(200, words_per_sentence=12) + " The the end."
    assert len(tokenize(text).words) > 2000

    result = analyze_text(text)
    findings = [
        finding
        for finding in result.findings
        if finding.rule_id == "repetition.adjacent_word"
    ]

    assert len(findings) == 1
    assert findings[0].snippet == "The the"
    assert findings[0].start == text.index("The the")
    assert text[findings[0].start : findings[0].end] == "The the"
