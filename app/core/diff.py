"""Word-level diff for ``POST /api/v1/compare`` (API_CONTRACT.md section 3.5).

The document is split into alternating whitespace and non-whitespace tokens, so
every character belongs to exactly one token and the ops reconstruct both texts
byte-for-byte:

* original = equal + delete (in order)
* revised = equal + insert (in order)

``difflib.SequenceMatcher`` (standard library, no dependency) matches tokens;
``replace`` blocks are emitted as a delete followed by an insert.

``meaning_checks`` repeats the cheap checks that do not need a suggestion span:
the numeric-token multiset, the negation count, and every protected span from
the original. A ``True`` value means the check found no difference; it is not a
claim that the meaning is preserved (PROJECT_RULES C3).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher

from app.core.protected import find_protected_spans
from app.core.safety_checks import NEGATION_PATTERN

# Whitespace runs and non-whitespace runs are separate tokens; whitespace is
# significant because the diff must reproduce both texts exactly.
_TOKEN_PATTERN = re.compile(r"\s+|\S+")
_NUMBER_PATTERN = re.compile(r"(?<!\w)\d[\d,]*(?:\.\d+)?%?(?!\w)")

DIFF_OPS = frozenset({"equal", "insert", "delete"})


@dataclass(frozen=True)
class DiffOp:
    """One diff operation; ``text`` is the exact token text for that side."""

    op: str
    text: str

    def __post_init__(self) -> None:
        if self.op not in DIFF_OPS:
            raise ValueError(f"Unknown diff operation: {self.op}")


@dataclass(frozen=True)
class MeaningChecks:
    """The automated checks the compare endpoint reports."""

    numbers_preserved: bool
    protected_terms_preserved: bool
    negations_preserved: bool
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class DiffResult:
    """The diff and its meaning checks."""

    diff: tuple[DiffOp, ...]
    meaning_checks: MeaningChecks


def _tokens(text: str) -> list[str]:
    return _TOKEN_PATTERN.findall(text)


def _extend(ops: list[DiffOp], op: str, text: str) -> None:
    """Append one op, merging with an identical previous op."""
    if not text:
        return
    if ops and ops[-1].op == op:
        ops[-1] = DiffOp(op=op, text=ops[-1].text + text)
        return
    ops.append(DiffOp(op=op, text=text))


def word_diff(original: str, revised: str) -> list[DiffOp]:
    """Return the ordered word-level diff between ``original`` and ``revised``."""
    original_tokens = _tokens(original)
    revised_tokens = _tokens(revised)
    matcher = SequenceMatcher(
        None, original_tokens, revised_tokens, autojunk=False
    )

    ops: list[DiffOp] = []
    for tag, first_start, first_end, second_start, second_end in matcher.get_opcodes():
        if tag == "equal":
            _extend(ops, "equal", "".join(original_tokens[first_start:first_end]))
        elif tag == "delete":
            _extend(ops, "delete", "".join(original_tokens[first_start:first_end]))
        elif tag == "insert":
            _extend(ops, "insert", "".join(revised_tokens[second_start:second_end]))
        else:  # replace
            _extend(ops, "delete", "".join(original_tokens[first_start:first_end]))
            _extend(ops, "insert", "".join(revised_tokens[second_start:second_end]))

    return ops


def _numbers_preserved(original: str, revised: str) -> bool:
    return Counter(_NUMBER_PATTERN.findall(original)) == Counter(
        _NUMBER_PATTERN.findall(revised)
    )


def _negations_preserved(original: str, revised: str) -> bool:
    return len(NEGATION_PATTERN.findall(original)) == len(
        NEGATION_PATTERN.findall(revised)
    )


def _protected_snippets(text: str) -> list[str]:
    return [text[span.start : span.end] for span in find_protected_spans(text)]


def _protected_terms_preserved(original: str, revised: str) -> bool:
    """Every protected span of the original must still appear in the revised text."""
    original_snippets = Counter(_protected_snippets(original))
    revised_snippets = Counter(_protected_snippets(revised))
    return all(
        revised_snippets[snippet] >= count
        for snippet, count in original_snippets.items()
    )


def check_meaning(original: str, revised: str) -> MeaningChecks:
    """Run the cheap meaning checks reported by ``/compare``."""
    numbers = _numbers_preserved(original, revised)
    negations = _negations_preserved(original, revised)
    protected = _protected_terms_preserved(original, revised)

    warnings: list[str] = []
    if not numbers:
        warnings.append("The set of numeric tokens differs between the two texts.")
    if not negations:
        warnings.append("The number of negations differs between the two texts.")
    if not protected:
        warnings.append(
            "A protected number, date, name, quotation or technical term from "
            "the original is missing from the revised text."
        )

    return MeaningChecks(
        numbers_preserved=numbers,
        protected_terms_preserved=protected,
        negations_preserved=negations,
        warnings=tuple(warnings),
    )


def compare_texts(original: str, revised: str) -> DiffResult:
    """Return the diff and the meaning checks for one revision."""
    return DiffResult(
        diff=tuple(word_diff(original, revised)),
        meaning_checks=check_meaning(original, revised),
    )
