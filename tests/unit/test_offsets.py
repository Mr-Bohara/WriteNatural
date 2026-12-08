"""Offset convention tests, including the emoji/accent conversion (DEC-021)."""

from __future__ import annotations

import pytest

from app.core.offsets import (
    OffsetError,
    code_point_length,
    code_point_to_utf16,
    is_valid_span,
    slice_span,
    utf16_to_code_point,
    validate_span,
)

UNICODE_TEXT = "Café 😀 done."


def test_code_point_length_counts_code_points_not_utf16_units() -> None:
    # C a f é space emoji space d o n e .  -> 12 code points, 13 UTF-16 units.
    assert code_point_length(UNICODE_TEXT) == 12
    assert len(UNICODE_TEXT.encode("utf-16-le")) // 2 == 13


def test_valid_span_accepts_zero_width_and_full_span() -> None:
    assert is_valid_span("abc", 0, 0)
    assert is_valid_span("abc", 0, 3)
    assert validate_span("abc", 1, 2) == (1, 2)


@pytest.mark.parametrize(
    ("start", "end"),
    [(-1, 0), (0, 4), (2, 1), (0, 99)],
)
def test_invalid_spans_raise(start: int, end: int) -> None:
    assert not is_valid_span("abc", start, end)
    with pytest.raises(OffsetError):
        validate_span("abc", start, end)


def test_non_integer_offsets_are_rejected() -> None:
    with pytest.raises(OffsetError):
        validate_span("abc", 0, 1.5)  # type: ignore[arg-type]


def test_slice_span_returns_exact_code_points() -> None:
    # "done" starts after the emoji (two UTF-16 units) but at code point 7.
    assert slice_span(UNICODE_TEXT, 7, 11) == "done"
    assert UNICODE_TEXT[7:11] == "done"


def test_emoji_conversion_matches_javascript_utf16_indices() -> None:
    # UTF-16 layout: C0 a1 f2 é3 space4 emoji(5,6) space7 d8 o9 n10 e11 .12
    assert code_point_to_utf16(UNICODE_TEXT, 5) == 5
    assert code_point_to_utf16(UNICODE_TEXT, 6) == 7
    assert code_point_to_utf16(UNICODE_TEXT, 11) == 12
    assert utf16_to_code_point(UNICODE_TEXT, 5) == 5
    assert utf16_to_code_point(UNICODE_TEXT, 7) == 6
    assert utf16_to_code_point(UNICODE_TEXT, 12) == 11


def test_accented_character_is_one_utf16_unit() -> None:
    assert code_point_to_utf16(UNICODE_TEXT, 4) == 4
    assert utf16_to_code_point(UNICODE_TEXT, 4) == 4


def test_utf16_end_of_text_is_code_point_end() -> None:
    assert code_point_to_utf16(UNICODE_TEXT, 12) == 13
    assert utf16_to_code_point(UNICODE_TEXT, 13) == 12


def test_index_inside_surrogate_pair_is_rejected() -> None:
    with pytest.raises(OffsetError):
        utf16_to_code_point(UNICODE_TEXT, 6)


def test_conversion_round_trips_on_mixed_text() -> None:
    text = "naïve — résumé 🎉 日本"
    for code_point in range(len(text) + 1):
        utf16_index = code_point_to_utf16(text, code_point)
        assert utf16_to_code_point(text, utf16_index) == code_point
