"""Text input models with the limits documented in API_CONTRACT.md section 1.

Limits come from `app.config.settings` (50,000 words / 500,000 characters) so a
threshold is changed in one place. Character counting uses Unicode code points,
matching the offset convention in DEC-021.

Validation raises *typed* errors so the handler can answer with the right
contract status: type ``text_too_long`` becomes 413, everything else 422.
"""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator
from pydantic_core import PydanticCustomError

from app.config import settings

# Tab, newline and carriage return are legitimate in prose; other C0 controls
# and DEL are rejected (SECURITY_PRIVACY.md section 4.2, DEC-035).
_ALLOWED_CONTROL_CHARACTERS = {"\t", "\n", "\r"}


def validate_text_value(value: str) -> str:
    """Reject empty text, control characters, and text beyond the limits.

    Shared by every request model that accepts user text, so the analyze
    endpoint cannot drift from the documented limits.
    """
    if not value.strip():
        raise PydanticCustomError(
            "empty_text",
            "Text must not be empty.",
        )

    for character in value:
        is_forbidden_control = (
            ord(character) < 32 and character not in _ALLOWED_CONTROL_CHARACTERS
        ) or ord(character) == 127
        if is_forbidden_control:
            raise PydanticCustomError(
                "control_character",
                "The text contains a control character that is not allowed.",
            )

    # Whitespace splitting is intentional here: this is a coarse size guard,
    # not the analyzer's word count.
    word_count = len(value.split())
    if word_count > settings.max_words:
        raise PydanticCustomError(
            "text_too_long",
            "The text is longer than the {max_words} word limit.",
            {"max_words": settings.max_words, "received_words": word_count},
        )

    character_count = len(value)
    if character_count > settings.max_chars:
        raise PydanticCustomError(
            "text_too_long",
            "The text is longer than the {max_chars} character limit.",
            {"max_chars": settings.max_chars, "received_chars": character_count},
        )

    return value


class TextRequest(BaseModel):
    """A block of text submitted for analysis in a later build step."""

    text: str = Field(description="The text to process. Never logged or altered.")

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        """Reject empty text, control characters, and text beyond the limits."""
        return validate_text_value(value)
