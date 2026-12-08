"""Regression dataset for build step 4 (TESTING_STRATEGY.md section 6).

Every fixture is a directory with ``input.txt`` and ``expected_suggestions.json``.
The expected file names the suggestion by its exact ``original`` text and a
1-based ``occurrence`` instead of hard-coded offsets, so a reviewed expectation
states what should change, not where an implementation happened to put it.

Beyond the expected suggestions, every case is checked for:

* suggestions never overlapping;
* no suggestion intersecting a protected span;
* no suggestion inside a sentence that contains protected content;
* applying zero suggestions returning the byte-identical input;
* the protected-token multiset (numbers, dates, names/terms, URLs, emails,
  code, quoted text) surviving an apply-all.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import pytest

from app.core.protected import find_protected_spans, overlaps, spans_overlap
from app.core.rewriter import generate_suggestions
from app.core.tokenizer import tokenize
from app.services.rewrite_service import AcceptedSuggestion, apply_suggestions

FIXTURE_ROOT = Path(__file__).resolve().parent.parent / "fixtures" / "regression"
NUMBER_PATTERN = re.compile(r"(?<!\w)\d[\d,]*(?:\.\d+)?%?(?!\w)")

PROTECTED_GROUPS = {
    "number": {"number"},
    "date": {"date"},
    "name_or_term": {"camelcase", "allcaps", "term"},
    "url_or_email": {"url", "email"},
    "code": {"code"},
    "quoted": {"quoted"},
}


def fixture_directories() -> list[Path]:
    return sorted(
        path
        for path in FIXTURE_ROOT.iterdir()
        if path.is_dir()
        if path.name.startswith("case_")
        if not path.name.startswith("__pycache__")
    )


def load_case(directory: Path) -> tuple[str, dict]:
    text = (directory / "input.txt").read_text(encoding="utf-8", newline="")
    expected = json.loads(
        (directory / "expected_suggestions.json").read_text(encoding="utf-8")
    )
    return text, expected


def locate(text: str, snippet: str, occurrence: int) -> int:
    """Return the start of the ``occurrence``-th exact match of ``snippet``."""
    start = -1
    for _ in range(occurrence):
        start = text.find(snippet, start + 1)
        if start < 0:
            raise AssertionError(f"Snippet not found in fixture: {snippet!r}")
    return start


def expected_suggestions(text: str, expected: dict) -> list[tuple]:
    rows: list[tuple] = []
    for item in expected["suggestions"]:
        start = locate(text, item["original"], item.get("occurrence", 1))
        rows.append(
            (
                item["rule_id"],
                start,
                start + len(item["original"]),
                item["original"],
                item["replacement"],
                tuple(item.get("warnings", ())),
            )
        )
    return sorted(rows, key=lambda row: row[1])


def actual_suggestions(result) -> list[tuple]:
    return [
        (
            suggestion.rule_id,
            suggestion.start,
            suggestion.end,
            suggestion.original,
            suggestion.replacement,
            tuple(warning.code for warning in suggestion.warnings),
        )
        for suggestion in result.suggestions
    ]


def run_case(directory: Path):
    text, expected = load_case(directory)
    result = generate_suggestions(
        text,
        user_terms=expected["protected_terms"],
        strength=expected["strength"],
    )
    return text, expected, result


def apply_all(text: str, result) -> str:
    accepted = [
        AcceptedSuggestion(
            id=suggestion.id,
            start=suggestion.start,
            end=suggestion.end,
            replacement=suggestion.replacement,
            original=suggestion.original,
        )
        for suggestion in result.suggestions
    ]
    return apply_suggestions(text, accepted, [s.id for s in result.suggestions]).text


def protected_snippets(text: str, kinds: set[str]) -> Counter:
    return Counter(
        text[span.start : span.end]
        for span in find_protected_spans(text)
        if span.kind in kinds
    )


@pytest.mark.parametrize("directory", fixture_directories(), ids=lambda path: path.name)
def test_expected_suggestions_match(directory: Path) -> None:
    text, expected, result = run_case(directory)

    assert actual_suggestions(result) == expected_suggestions(text, expected)
    assert list(result.suggestions) == sorted(
        result.suggestions, key=lambda suggestion: suggestion.start
    )
    assert [suggestion.id for suggestion in result.suggestions] == [
        f"s_{index:03d}" for index in range(1, len(result.suggestions) + 1)
    ]
    assert len(result.unchanged_sentences) == expected["unchanged"]


@pytest.mark.parametrize("directory", fixture_directories(), ids=lambda path: path.name)
def test_suggestions_never_overlap(directory: Path) -> None:
    _, _, result = run_case(directory)

    for first, second in zip(result.suggestions, result.suggestions[1:]):
        assert first.end <= second.start


@pytest.mark.parametrize("directory", fixture_directories(), ids=lambda path: path.name)
def test_no_suggestion_touches_protected_content(directory: Path) -> None:
    text, expected, result = run_case(directory)
    protected = find_protected_spans(text, expected["protected_terms"])

    for suggestion in result.suggestions:
        assert not overlaps(protected, suggestion.start, suggestion.end)


@pytest.mark.parametrize("directory", fixture_directories(), ids=lambda path: path.name)
def test_sentences_with_protected_content_are_left_unchanged(directory: Path) -> None:
    text, expected, result = run_case(directory)
    protected = find_protected_spans(text, expected["protected_terms"])
    sentences = tokenize(text).sentences

    guarded = [
        sentence
        for sentence in sentences
        if any(
            spans_overlap(sentence.start, sentence.end, span.start, span.end)
            for span in protected
        )
    ]
    for sentence in guarded:
        assert not any(
            sentence.start <= suggestion.start < sentence.end
            for suggestion in result.suggestions
        )


@pytest.mark.parametrize("directory", fixture_directories(), ids=lambda path: path.name)
def test_zero_accepted_suggestions_is_byte_identical(directory: Path) -> None:
    text, _, _ = run_case(directory)

    assert apply_suggestions(text, [], []).text == text
    assert apply_suggestions(text, [], []).text.encode("utf-8") == text.encode("utf-8")


@pytest.mark.parametrize("directory", fixture_directories(), ids=lambda path: path.name)
def test_protected_tokens_survive_apply_all(directory: Path) -> None:
    text, _, result = run_case(directory)
    applied = apply_all(text, result)

    assert Counter(NUMBER_PATTERN.findall(applied)) == Counter(
        NUMBER_PATTERN.findall(text)
    )
    for group, kinds in PROTECTED_GROUPS.items():
        original_counts = protected_snippets(text, kinds)
        applied_counts = protected_snippets(applied, kinds)
        missing = {
            snippet: count
            for snippet, count in original_counts.items()
            if applied_counts[snippet] < count
        }
        assert not missing, f"{group} changed in {directory.name}: {missing}"
    # User-managed terms are not returned by find_protected_spans without the
    # list, so check them directly as well.
    for term in json.loads(
        (directory / "expected_suggestions.json").read_text(encoding="utf-8")
    )["protected_terms"]:
        assert applied.count(term) == text.count(term)


def test_dataset_has_thirty_reviewed_passages() -> None:
    directories = fixture_directories()

    assert len(directories) == 30
    for directory in directories:
        text, expected = load_case(directory)
        assert text.strip()
        assert expected["notes"].strip()
        assert isinstance(expected["suggestions"], list)
        assert expected["strength"] in {"light", "moderate"}


def test_protected_token_suite_reports_one_hundred_percent() -> None:
    """Aggregate proof for the gate: every case, every protected group."""
    total_checks = 0
    passed_checks = 0
    failures: list[str] = []

    for directory in fixture_directories():
        text, _, result = run_case(directory)
        applied = apply_all(text, result)
        for group, kinds in PROTECTED_GROUPS.items():
            total_checks += 1
            original_counts = protected_snippets(text, kinds)
            applied_counts = protected_snippets(applied, kinds)
            ok = all(
                applied_counts[snippet] >= count
                for snippet, count in original_counts.items()
            )
            if ok:
                passed_checks += 1
            else:
                failures.append(f"{directory.name}:{group}")

    assert not failures
    assert passed_checks == total_checks
    assert total_checks == 30 * len(PROTECTED_GROUPS)
