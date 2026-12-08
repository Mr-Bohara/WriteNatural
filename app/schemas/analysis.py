"""Request and response models for POST /api/v1/analyze (API_CONTRACT.md 3.2).

The response models are the contract shape exactly: ``statistics``,
``readability``, ``findings``, ``skipped_rules`` and ``processing_ms``. Text
validation is shared with ``schemas/text.py`` so both endpoints enforce the same
empty/control/limit rules.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.text import validate_text_value


class AnalyzeOptions(BaseModel):
    """Options accepted by the analyze endpoint. English only in v1."""

    language: str = Field(default="en", description="Only 'en' is supported.")

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        if value != "en":
            raise ValueError("Only English ('en') is supported.")
        return value


class AnalyzeRequest(BaseModel):
    """A document to analyze."""

    text: str = Field(description="The text to analyze. Never logged or altered.")
    options: AnalyzeOptions = Field(default_factory=AnalyzeOptions)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return validate_text_value(value)


class StatisticsModel(BaseModel):
    """Counts from app.core.statistics."""

    characters: int
    words: int
    sentences: int
    paragraphs: int
    avg_words_per_sentence: float


class ReadabilityModel(BaseModel):
    """Approximate scores plus the estimator's method note."""

    flesch_reading_ease: float
    flesch_kincaid_grade: float
    method_note: str


class FindingModel(BaseModel):
    """One finding with DEC-021 code-point offsets."""

    id: str
    rule_id: str
    category: Literal[
        "grammar", "repetition", "structure", "readability", "vocabulary", "style"
    ]
    severity: Literal["info", "warning", "error"]
    start: int
    end: int
    snippet: str
    message: str
    suggestion: str | None = None


class AnalyzeResponse(BaseModel):
    """The exact response shape documented in API_CONTRACT.md section 3.2."""

    statistics: StatisticsModel
    readability: ReadabilityModel
    findings: list[FindingModel]
    skipped_rules: list[str]
    processing_ms: int
