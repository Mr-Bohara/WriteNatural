"""Offset validation and the single offset convention (DEC-021).

Every offset in this project is a **Unicode code-point** index into the exact
submitted text: 0-based, start-inclusive, end-exclusive. Python strings are
already code-point sequences, so ``text[start:end]`` is the canonical slice.

JavaScript counts UTF-16 code units instead, which differ for characters above
U+FFFF (emoji) and for everything after them. The frontend must convert with
the two helpers below before touching a ``textarea`` selection; a client must
never send UTF-16 indices to the API (API_CONTRACT.md section 1).
"""

from __future__ import annotations


class OffsetError(ValueError):
    """An offset or span does not follow the DEC-021 convention."""


def code_point_length(text: str) -> int:
    """Return the number of Unicode code points, which is ``len`` for str."""
    return len(text)


def is_valid_span(text: str, start: int, end: int) -> bool:
    """Return whether ``[start, end)`` is inside ``text`` and well ordered."""
    if not isinstance(start, int) or not isinstance(end, int):
        return False
    return 0 <= start <= end <= len(text)


def validate_span(text: str, start: int, end: int) -> tuple[int, int]:
    """Return the span unchanged, or raise :class:`OffsetError`.

    Rules and services call this before publishing a finding so a broken rule
    cannot leak an out-of-range offset to the frontend.
    """
    if not isinstance(start, int) or not isinstance(end, int):
        raise OffsetError("Offsets must be integers.")
    if start < 0 or end < 0:
        raise OffsetError("Offsets must not be negative.")
    if start > end:
        raise OffsetError("The start offset must not be after the end offset.")
    if end > len(text):
        raise OffsetError("The end offset is past the end of the text.")
    return start, end


def slice_span(text: str, start: int, end: int) -> str:
    """Validate ``[start, end)`` and return the exact substring."""
    validate_span(text, start, end)
    return text[start:end]


def code_point_to_utf16(text: str, index: int) -> int:
    """Convert a code-point index to a JavaScript UTF-16 code-unit index."""
    if not isinstance(index, int) or index < 0 or index > len(text):
        raise OffsetError("The code-point index is outside the text.")
    units = 0
    for character in text[:index]:
        units += 2 if ord(character) > 0xFFFF else 1
    return units


def utf16_to_code_point(text: str, index: int) -> int:
    """Convert a JavaScript UTF-16 code-unit index to a code-point index.

    An index that falls in the middle of a surrogate pair is rejected rather
    than rounded: a browser selection can only end on a real character
    boundary, so a mid-pair index signals a client bug.
    """
    utf16_length = sum(2 if ord(character) > 0xFFFF else 1 for character in text)
    if not isinstance(index, int) or index < 0 or index > utf16_length:
        raise OffsetError("The UTF-16 index is outside the text.")

    units = 0
    for code_point, character in enumerate(text):
        if units == index:
            return code_point
        width = 2 if ord(character) > 0xFFFF else 1
        if units + width > index:
            raise OffsetError("The UTF-16 index falls inside a surrogate pair.")
        units += width

    if units == index:
        return len(text)
    raise OffsetError("The UTF-16 index is outside the text.")
