"""Sentence, word and paragraph segmentation with code-point offsets.

All offsets follow DEC-021 (see :mod:`app.core.offsets`): 0-based,
end-exclusive, counted in Unicode code points.

Sentence splitting is deliberately conservative and English-only
(ARCHITECTURE.md TC-4):

* A boundary needs a terminal run ``. ! ? …`` followed by whitespace (or the
  end of the paragraph) and then a character that is not lowercase. This keeps
  unknown abbreviations such as "approx. the" inside one sentence.
* Common titles and abbreviations are recognized ("Dr.", "e.g.", "U.S.").
* A period between digits ("3.5") is never a boundary.
* Closing quotes/brackets right after the terminal belong to the sentence.
* Paragraph breaks (blank lines, CRLF or LF) always end a sentence.

Known limitation, documented rather than hidden: a sentence that starts with a
lowercase letter right after a period is merged with the previous sentence, and
an abbreviation missing from the list can still cause a split.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# ``\d[\d,]*`` keeps "1,200" and "42" together; the decimal branch keeps
# "3.5" together. The word branch keeps internal apostrophes/hyphens
# ("don't", "well-known") and dotted acronyms ("U.S.") as one token, but never
# a trailing period ("cat." -> "cat").
_WORD_PATTERN = re.compile(
    r"\d[\d,]*(?:\.\d+)?"
    r"|[^\W_]+(?:['’\-][^\W_]+)*(?:\.[^\W_]+)*"
)

# One or more blank lines. CRLF, LF and lone CR all count.
_PARAGRAPH_BREAK = re.compile(r"(?:\r\n|\r|\n)(?:[ \t]*(?:\r\n|\r|\n))+")

_TERMINALS = frozenset(".!?…")
_CLOSERS = frozenset("\"'”’)]}»")
_CONNECTORS = frozenset(",;:")

# Unambiguous even in lowercase: "etc. the" stays one sentence.
_ALWAYS_ABBREVIATIONS = frozenset(
    """
    etc eg ie vs approx cf al pp vol ch sec art fig figs no nos inc ltd co corp
    dept est univ assn bros dist ave blvd rd pkwy seq ca
    """.split()
)

# Only when capitalized: lowercase "sat", "mar", "may" and "am" are ordinary
# words, so treating them as abbreviations would merge real sentences.
_CAPITALIZED_ABBREVIATIONS = frozenset(
    """
    mr mrs ms dr prof sr jr st mt gen gov sen rep rev hon capt col sgt lt cmdr
    pres jan feb mar apr jun jul aug sep sept oct nov dec mon tue tues wed thu
    thur thurs fri sat sun am pm ph.d u.s u.k
    """.split()
)


@dataclass(frozen=True)
class Word:
    """A single word token with its code-point span."""

    start: int
    end: int
    text: str


@dataclass(frozen=True)
class Sentence:
    """A sentence span and its words (whitespace between sentences excluded)."""

    start: int
    end: int
    text: str
    words: tuple[Word, ...]

    @property
    def word_count(self) -> int:
        return len(self.words)


@dataclass(frozen=True)
class Paragraph:
    """A non-empty paragraph span with surrounding whitespace trimmed."""

    start: int
    end: int
    text: str


@dataclass(frozen=True)
class TokenizedText:
    """The full result of tokenizing one document."""

    text: str
    sentences: tuple[Sentence, ...]
    words: tuple[Word, ...]
    paragraphs: tuple[Paragraph, ...]

    @property
    def word_count(self) -> int:
        return len(self.words)

    def words_between(self, start: int, end: int) -> tuple[Word, ...]:
        """Return the words fully inside ``[start, end)``."""
        return tuple(word for word in self.words if word.start >= start and word.end <= end)


def split_paragraph_spans(text: str) -> list[tuple[int, int]]:
    """Return trimmed spans of non-empty paragraphs in document order."""
    spans: list[tuple[int, int]] = []
    cursor = 0

    for match in _PARAGRAPH_BREAK.finditer(text):
        _append_trimmed(text, cursor, match.start(), spans)
        cursor = match.end()
    _append_trimmed(text, cursor, len(text), spans)
    return spans


def _append_trimmed(
    text: str, start: int, end: int, spans: list[tuple[int, int]]
) -> None:
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    if start < end:
        spans.append((start, end))


def _scans_back_as_abbreviation(text: str, lower_bound: int, dot_index: int) -> bool:
    """Decide whether the period at ``dot_index`` ends a known abbreviation."""
    start = dot_index
    while start > lower_bound and (text[start - 1].isalnum() or text[start - 1] == "."):
        start -= 1
    token = text[start:dot_index]
    if not token:
        return False

    segments = token.split(".")
    if len(segments) > 1 and all(len(segment) == 1 and segment.isalpha() for segment in segments):
        return True  # U.S., e.g., i.e., a.m.
    if len(token) == 1 and token.isalpha() and token.isupper():
        return True  # an initial such as "J. K. Rowling"

    lowered = token.lower()
    if lowered in _ALWAYS_ABBREVIATIONS:
        return True
    return token[0].isupper() and lowered in _CAPITALIZED_ABBREVIATIONS


def _is_decimal_point(text: str, dot_index: int) -> bool:
    return (
        dot_index > 0
        and text[dot_index - 1].isdigit()
        and dot_index + 1 < len(text)
        and text[dot_index + 1].isdigit()
    )


def _is_boundary(
    text: str, lower_bound: int, upper_bound: int, terminal_start: int, terminal_end: int
) -> bool:
    """Decide whether the terminal run ending at ``terminal_end`` closes a sentence."""
    terminal = text[terminal_start : terminal_end + 1]

    lookahead = terminal_end + 1
    while lookahead < upper_bound and text[lookahead] in _CLOSERS:
        lookahead += 1
    if lookahead >= upper_bound:
        return True
    if not text[lookahead].isspace():
        return False  # attached punctuation: "3.5", "U.S.", "e.g.,"

    following = lookahead
    while following < upper_bound and text[following].isspace():
        following += 1
    if following >= upper_bound:
        return True
    next_character = text[following]
    if next_character in _CONNECTORS:
        return False

    if terminal == ".":
        # A period after a complete, non-abbreviation word ends the sentence
        # even when the next word starts lowercase (informal prose, generated
        # text, lists). Known abbreviations and decimals were excluded above.
        if _is_decimal_point(text, terminal_start):
            return False
        if _scans_back_as_abbreviation(text, lower_bound, terminal_start):
            return False
        return True

    # "?" and "!" followed by lowercase are usually a dialogue tag
    # ("Really?" she asked) rather than a new sentence. An ellipsis only ends
    # a sentence before a capital/digit/quote; "well... maybe" stays one.
    return not next_character.islower()


def split_sentence_spans(
    text: str, paragraph_start: int, paragraph_end: int
) -> list[tuple[int, int]]:
    """Return sentence spans inside one paragraph span."""
    spans: list[tuple[int, int]] = []
    sentence_start: int | None = None
    index = paragraph_start

    while index < paragraph_end:
        character = text[index]
        if sentence_start is None and not character.isspace():
            sentence_start = index

        if character in _TERMINALS and sentence_start is not None:
            terminal_end = index
            while terminal_end + 1 < paragraph_end and text[terminal_end + 1] in _TERMINALS:
                terminal_end += 1
            if _is_boundary(text, paragraph_start, paragraph_end, index, terminal_end):
                boundary_end = terminal_end
                while boundary_end + 1 < paragraph_end and text[boundary_end + 1] in _CLOSERS:
                    boundary_end += 1
                spans.append((sentence_start, boundary_end + 1))
                sentence_start = None
                index = boundary_end + 1
                continue
            index = terminal_end + 1
            continue
        index += 1

    if sentence_start is not None:
        spans.append((sentence_start, paragraph_end))
    return spans


def split_words(text: str, start: int = 0, end: int | None = None) -> list[Word]:
    """Return word tokens inside ``[start, end)`` with absolute offsets."""
    if end is None:
        end = len(text)
    return [
        Word(start=match.start(), end=match.end(), text=match.group())
        for match in _WORD_PATTERN.finditer(text, start, end)
    ]


def tokenize(text: str) -> TokenizedText:
    """Tokenize ``text`` into paragraphs, sentences and words."""
    paragraphs: list[Paragraph] = []
    sentences: list[Sentence] = []
    words: list[Word] = []

    for paragraph_start, paragraph_end in split_paragraph_spans(text):
        paragraphs.append(
            Paragraph(
                start=paragraph_start,
                end=paragraph_end,
                text=text[paragraph_start:paragraph_end],
            )
        )
        for sentence_start, sentence_end in split_sentence_spans(
            text, paragraph_start, paragraph_end
        ):
            sentence_words = tuple(split_words(text, sentence_start, sentence_end))
            sentences.append(
                Sentence(
                    start=sentence_start,
                    end=sentence_end,
                    text=text[sentence_start:sentence_end],
                    words=sentence_words,
                )
            )
            words.extend(sentence_words)

    return TokenizedText(
        text=text,
        sentences=tuple(sentences),
        words=tuple(words),
        paragraphs=tuple(paragraphs),
    )
