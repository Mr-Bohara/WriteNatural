"""Document counts for the analysis panel (FR-010).

Definitions are fixed here so the API cannot drift:

* ``characters`` — every Unicode code point in the submitted text, including
  whitespace and line breaks (identical to the 500,000-character limit count).
* ``words`` — tokens from :func:`app.core.tokenizer.tokenize`; numbers count,
  punctuation does not.
* ``sentences`` — terminal punctuation or paragraph end delimits a sentence.
* ``paragraphs`` — non-empty blocks separated by one or more blank lines.
* ``avg_words_per_sentence`` — words / sentences, rounded to one decimal; 0.0
  when there is no sentence (empty text is rejected before this runs).
"""

from __future__ import annotations

from dataclasses import dataclass

from app.core.tokenizer import TokenizedText, tokenize


@dataclass(frozen=True)
class TextStatistics:
    """The counts required by API_CONTRACT.md section 3.2."""

    characters: int
    words: int
    sentences: int
    paragraphs: int
    avg_words_per_sentence: float


def compute_statistics(text: str, tokens: TokenizedText | None = None) -> TextStatistics:
    """Compute counts without re-tokenizing when ``tokens`` is supplied."""
    if tokens is None:
        tokens = tokenize(text)

    words = tokens.word_count
    sentences = len(tokens.sentences)
    average = round(words / sentences, 1) if sentences else 0.0

    return TextStatistics(
        characters=len(text),
        words=words,
        sentences=sentences,
        paragraphs=len(tokens.paragraphs),
        avg_words_per_sentence=average,
    )
