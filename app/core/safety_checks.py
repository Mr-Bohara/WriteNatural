"""Meaning-risk checks for rewrite suggestions (TESTING_STRATEGY.md section 5.6).

Six triggers, each independent, each returning a warning code and plain-English
message:

1. ``protected_content_changed`` / ``protected_content_moved`` — a number,
   date, name, quoted passage, technical term, URL, email or code span inside
   the replaced text would change or move position.
2. ``negation_changed`` — the number of negation words changes.
3. ``quantifier_or_modal_changed`` — a quantifier or modal changes.
4. ``conjunction_changed`` — a logical connector in the replaced text is
   replaced by a different one.
5. ``pronoun_reference_risk`` — the edit introduces a sentence boundary and the
   next clause starts with a pronoun, so its antecedent may change.
6. ``low_confidence`` — the rule itself is marked low confidence.

These checks are pattern-based, so a clean result means "none of the six
triggers fired", never "the meaning is preserved" (PROJECT_RULES C3). The
rewriter attaches every warning to its suggestion; the user decides.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from collections.abc import Sequence

from app.core.protected import ProtectedSpan, find_protected_spans
from app.core.tokenizer import split_words

NEGATION_PATTERN = re.compile(r"\b(?:not|no|never|none|neither|nobody|nothing)\b|n['’]t\b", re.IGNORECASE)

QUANTIFIERS = frozenset(
    """
    all some most every each any few many much several both either only enough
    """.split()
)

MODALS = frozenset(
    """
    must should may might can could will would shall ought cannot
    """.split()
)

LOGICAL_CONNECTORS = frozenset(
    """
    but because although though so whereas while yet however therefore if unless
    """.split()
)

PRONOUNS = frozenset(
    """
    i me my mine we us our ours you your yours he him his she her hers it its
    they them their theirs this that these those which who whom whose
    """.split()
)

_SENTENCE_BOUNDARY = re.compile(r"[.!?…]\s+")


@dataclass(frozen=True)
class Warning:
    """One meaning-risk warning attached to a suggestion."""

    code: str
    message: str


def _words(text: str) -> list[str]:
    return [word.text.casefold() for word in split_words(text)]



def _negation_count(text: str) -> int:
    return len(NEGATION_PATTERN.findall(text))


def _protected_snippets(text: str) -> list[str]:
    return [text[span.start : span.end] for span in find_protected_spans(text)]


def _protected_warnings(original: str, replacement: str) -> list[Warning]:
    original_snippets = _protected_snippets(original)
    replacement_snippets = _protected_snippets(replacement)
    if Counter(original_snippets) != Counter(replacement_snippets):
        return [
            Warning(
                code="protected_content_changed",
                message=(
                    "A number, date, name, quotation or technical term in the "
                    "replaced text would change. Check the meaning."
                ),
            )
        ]
    if original_snippets != replacement_snippets:
        return [
            Warning(
                code="protected_content_moved",
                message=(
                    "A number, date, name, quotation or technical term would "
                    "move position. Check the meaning."
                ),
            )
        ]
    return []


def _negation_warning(original: str, replacement: str) -> list[Warning]:
    if _negation_count(original) == _negation_count(replacement):
        return []
    return [
        Warning(
            code="negation_changed",
            message="The number of negations would change. Check the meaning.",
        )
    ]


def _quantifier_or_modal_warning(original: str, replacement: str) -> list[Warning]:
    original_words = _words(original)
    replacement_words = _words(replacement)
    for vocabulary, label in ((QUANTIFIERS, "quantifier"), (MODALS, "modal verb")):
        original_counts = Counter(
            word for word in original_words if word in vocabulary
        )
        replacement_counts = Counter(
            word for word in replacement_words if word in vocabulary
        )
        if original_counts != replacement_counts:
            return [
                Warning(
                    code="quantifier_or_modal_changed",
                    message=(
                        f"A {label} (such as all/some or must/may) would change. "
                        "Check the meaning."
                    ),
                )
            ]
    return []


def _conjunction_warning(original: str, replacement: str) -> list[Warning]:
    original_connectors = Counter(
        word for word in _words(original) if word in LOGICAL_CONNECTORS
    )
    if not original_connectors:
        return []
    replacement_connectors = Counter(
        word for word in _words(replacement) if word in LOGICAL_CONNECTORS
    )
    if original_connectors == replacement_connectors:
        return []
    return [
        Warning(
            code="conjunction_changed",
            message=(
                "A logical connector (such as but/because/although/so) would "
                "change. Check the meaning."
            ),
        )
    ]


def _starts_with_pronoun(text: str) -> bool:
    words = split_words(text)
    return bool(words) and words[0].text.casefold() in PRONOUNS


def _pronoun_warning(replacement: str, following_text: str) -> list[Warning]:
    introduces_boundary = False

    for match in _SENTENCE_BOUNDARY.finditer(replacement):
        if _starts_with_pronoun(replacement[match.end() :]):
            introduces_boundary = True
            break

    if not introduces_boundary and replacement.rstrip()[-1:] in ".!?…":
        if _starts_with_pronoun(following_text):
            introduces_boundary = True

    if not introduces_boundary:
        return []
    return [
        Warning(
            code="pronoun_reference_risk",
            message=(
                "The edit splits or joins sentences, and a pronoun may refer "
                "to something different. Check the meaning."
            ),
        )
    ]


def _confidence_warning(confidence: str) -> list[Warning]:
    if confidence != "low":
        return []
    return [
        Warning(
            code="low_confidence",
            message=(
                "This rewrite comes from a low-confidence rule. Check the meaning."
            ),
        )
    ]


def evaluate_suggestion(
    text: str,
    start: int,
    end: int,
    replacement: str,
    *,
    confidence: str,
    protected_spans: Sequence[ProtectedSpan] = (),
) -> tuple[Warning, ...]:
    """Return every meaning-risk warning for one proposed edit.

    ``text`` is the full document so the text after the span is available to
    the pronoun check. ``protected_spans`` is accepted for callers that already
    detected them; detection here is span-local so the check still works for a
    suggestion built by a test or a later rule.
    """
    del protected_spans  # Detection is recomputed on the two fragments below.
    original = text[start:end]
    following_text = text[end:]

    warnings = [
        *_protected_warnings(original, replacement),
        *_negation_warning(original, replacement),
        *_quantifier_or_modal_warning(original, replacement),
        *_conjunction_warning(original, replacement),
        *_pronoun_warning(replacement, following_text),
        *_confidence_warning(confidence),
    ]
    return tuple(warnings)
