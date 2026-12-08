"""Apply-suggestions tests (TESTING_STRATEGY.md section 5.8)."""

from __future__ import annotations

from app.services.rewrite_service import AcceptedSuggestion, apply_suggestions


def suggestion(
    text: str,
    snippet: str,
    replacement: str,
    *,
    suggestion_id: str = "s_001",
    with_original: bool = True,
) -> AcceptedSuggestion:
    start = text.index(snippet)
    return AcceptedSuggestion(
        id=suggestion_id,
        start=start,
        end=start + len(snippet),
        replacement=replacement,
        original=snippet if with_original else None,
    )


def test_zero_accepted_suggestions_returns_an_identical_string() -> None:
    for text in (
        "The team met early in order to review the draft.",
        "Line one.\r\nLine two.\r\n",
        "Café 😀 owners met in order to plan.",
        "",
    ):
        result = apply_suggestions(text, [], [])
        assert result.text == text
        assert result.text is text
        assert result.applied == ()
        assert result.skipped == ()


def test_one_suggestion_is_applied() -> None:
    text = "The team met early in order to review the draft."
    result = apply_suggestions(text, [suggestion(text, "in order to", "to")], ["s_001"])

    assert result.text == "The team met early to review the draft."
    assert result.applied == ("s_001",)
    assert result.skipped == ()


def test_multiple_suggestions_are_applied_end_to_start() -> None:
    text = "AAAA and BBBB and CCCC."
    first = suggestion(text, "AAAA", "X", suggestion_id="s_001")
    second = suggestion(text, "CCCC", "YY", suggestion_id="s_002")
    result = apply_suggestions(text, [first, second], ["s_001", "s_002"])

    assert result.text == "X and BBBB and YY."
    assert result.applied == ("s_001", "s_002")


def test_acceptance_order_does_not_change_the_result() -> None:
    text = "AAAA and BBBB and CCCC."
    first = suggestion(text, "AAAA", "X", suggestion_id="s_001")
    second = suggestion(text, "CCCC", "YY", suggestion_id="s_002")

    forward = apply_suggestions(text, [first, second], ["s_001", "s_002"])
    backward = apply_suggestions(text, [first, second], ["s_002", "s_001"])

    assert forward.text == backward.text


def test_only_accepted_ids_are_applied() -> None:
    text = "AAAA and BBBB and CCCC."
    first = suggestion(text, "AAAA", "X", suggestion_id="s_001")
    second = suggestion(text, "CCCC", "YY", suggestion_id="s_002")
    result = apply_suggestions(text, [first, second], ["s_002"])

    assert result.text == "AAAA and BBBB and YY."
    assert result.applied == ("s_002",)


def test_stale_suggestion_is_skipped() -> None:
    text = "The team met early in order to review the draft."
    stale = AcceptedSuggestion(
        id="s_001",
        start=text.index("in order to"),
        end=text.index("in order to") + len("in order to"),
        replacement="to",
        original="in order to",
    )
    changed_text = text.replace("in order to", "so that")

    result = apply_suggestions(changed_text, [stale], ["s_001"])

    assert result.text == changed_text
    assert result.applied == ()
    assert result.skipped == ("s_001",)


def test_out_of_range_span_is_skipped() -> None:
    text = "Short text."
    outside = AcceptedSuggestion(
        id="s_001", start=0, end=200, replacement="x", original=text
    )
    result = apply_suggestions(text, [outside], ["s_001"])

    assert result.text == text
    assert result.skipped == ("s_001",)


def test_reversed_span_is_skipped() -> None:
    text = "Short text."
    reversed_span = AcceptedSuggestion(
        id="s_001", start=5, end=2, replacement="x", original="text"
    )
    result = apply_suggestions(text, [reversed_span], ["s_001"])

    assert result.text == text
    assert result.skipped == ("s_001",)


def test_unknown_id_is_skipped() -> None:
    text = "The team met."
    result = apply_suggestions(text, [], ["s_999"])

    assert result.text == text
    assert result.skipped == ("s_999",)


def test_overlapping_accepted_suggestions_apply_only_the_first() -> None:
    text = "The team met early in order to review."
    first = suggestion(text, "met early", "arrived", suggestion_id="s_001")
    overlapping = suggestion(text, "early in order", "soon to", suggestion_id="s_002")
    result = apply_suggestions(text, [first, overlapping], ["s_001", "s_002"])

    assert result.text == "The team arrived in order to review."
    assert result.applied == ("s_001",)
    assert result.skipped == ("s_002",)


def test_duplicate_accepted_id_is_applied_once() -> None:
    text = "The team met early in order to review the draft."
    result = apply_suggestions(
        text, [suggestion(text, "in order to", "to")], ["s_001", "s_001"]
    )

    assert result.text == "The team met early to review the draft."
    assert result.applied == ("s_001",)
    assert result.skipped == ()


def test_missing_original_still_applies_by_offset() -> None:
    text = "The team met early in order to review the draft."
    result = apply_suggestions(
        text,
        [suggestion(text, "in order to", "to", with_original=False)],
        ["s_001"],
    )

    assert result.text == "The team met early to review the draft."


def test_crlf_and_unicode_are_preserved_around_an_edit() -> None:
    text = "Café 😀 line.\r\nThe editor met in order to check the headings.\r\n"
    result = apply_suggestions(text, [suggestion(text, "in order to", "to")], ["s_001"])

    assert result.text == "Café 😀 line.\r\nThe editor met to check the headings.\r\n"
    assert "\r\n" in result.text
