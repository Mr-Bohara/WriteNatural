"""Protected-span tests (FR-031 / PROJECT_RULES C4)."""

from __future__ import annotations

from app.core.protected import (
    find_protected_spans,
    overlaps,
    protected_span_at,
    spans_overlap,
)


def kinds(spans) -> list[str]:
    return [span.kind for span in spans]


def test_numbers_and_percentages_are_protected() -> None:
    text = "Sales rose 15% to $50,000 from 1,200 units at 3.5 percent."
    spans = find_protected_spans(text)

    snippets = [text[span.start : span.end] for span in spans]
    assert "15%" in snippets
    assert "$50,000" in snippets
    assert "1,200" in snippets
    assert "3.5" in snippets
    assert all(span.kind == "number" for span in spans)


def test_dates_and_times_are_protected() -> None:
    text = "It happened on 12 March 2025 at 3:30 PM, not 2025-03-12."
    snippets = [
        text[span.start : span.end]
        for span in find_protected_spans(text)
        if span.kind == "date"
    ]

    assert "12 March 2025" in snippets
    assert "3:30 PM" in snippets
    assert "2025-03-12" in snippets


def test_url_email_and_code_are_protected() -> None:
    text = "Write to a@b.com or see https://example.com/docs; run `print(x)`."
    spans = find_protected_spans(text)
    snippets = {text[span.start : span.end]: span.kind for span in spans}

    assert snippets["a@b.com"] == "email"
    assert snippets["https://example.com/docs"] == "url"
    assert snippets["`print(x)`"] == "code"


def test_quoted_text_is_protected() -> None:
    text = 'She said "do not change this" and “neither this” too.'
    snippets = [
        text[span.start : span.end]
        for span in find_protected_spans(text)
        if span.kind == "quoted"
    ]

    assert snippets == ['"do not change this"', "“neither this”"]


def test_camelcase_and_allcaps_heuristics() -> None:
    text = "We use FastAPI, SQLite and HTTP with JSON, plus iPhone."
    protected = {
        text[span.start : span.end]
        for span in find_protected_spans(text)
        if span.kind in {"camelcase", "allcaps"}
    }

    assert {"FastAPI", "SQLite", "HTTP", "JSON", "iPhone"} <= protected


def test_user_terms_are_protected_even_when_ordinary_words() -> None:
    text = "The project uses mango and banana."
    spans = find_protected_spans(text, ["mango"])
    snippets = [text[span.start : span.end] for span in spans]

    assert "mango" in snippets
    assert "banana" not in snippets
    assert any(span.kind == "term" for span in spans)


def test_user_term_is_case_sensitive_and_whole_word() -> None:
    assert find_protected_spans("mangos are here", ["mango"]) == []


def test_plain_prose_has_no_protected_spans() -> None:
    text = "The quick brown fox jumps over the lazy dog."
    assert find_protected_spans(text) == []


def test_spans_do_not_overlap_and_offsets_are_in_bounds() -> None:
    text = "On 12 March 2025, Dr. Lee emailed a@b.com from https://x.dev."
    spans = find_protected_spans(text, ["Dr. Lee"])

    for span in spans:
        assert 0 <= span.start < span.end <= len(text)
    for first, second in zip(spans, spans[1:]):
        assert first.end <= second.start


def test_overlap_helpers() -> None:
    spans = find_protected_spans("Cost is $50.")

    assert spans_overlap(0, 5, 4, 9)
    assert not spans_overlap(0, 4, 4, 9)
    assert overlaps(spans, 0, 20)
    assert not overlaps(spans, 0, 3)
    assert protected_span_at(spans, 9) is not None
    assert protected_span_at(spans, 0) is None


def test_empty_text_returns_no_spans() -> None:
    assert find_protected_spans("") == []
