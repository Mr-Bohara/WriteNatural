"""Request and response models for the rewrite, apply and compare endpoints
(API_CONTRACT.md sections 3.3–3.5).

These are Pydantic models so the API layer can accept the ``options`` dict
contract shape, ignore unknown option keys, and validate the text through the
shared validator in ``app.schemas.text``.

Two shapes are filled in where the contract leaves them open; both are recorded
in DECISIONS.md (DEC-042):

* a warning is ``{"code", "message"}`` so a client can test the exact trigger
  code and show the human message;
* ``POST /api/v1/rewrite/apply`` accepts an optional ``original`` on each
  supplied suggestion so a stale edit can be detected, which the contract
  requires even though its example request has no such field.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.diff import DiffOp, MeaningChecks
from app.core.protected import ProtectedSpan
from app.core.rewriter import DroppedSuggestion, Suggestion, UnchangedSentence
from app.schemas.text import validate_text_value


class RewriteOptions(BaseModel):
    """Options accepted by the rewrite endpoint.

    ``tone`` and unknown keys are accepted but not yet used, so a client that
    sends them does not get a validation error (the contract example carries
    ``tone``).
    """

    strength: str = Field(default="light")
    protected_terms: list[str] = Field(default_factory=list)
    tone: str = Field(default="neutral")

    model_config = ConfigDict(extra="allow")

    @field_validator("strength")
    @classmethod
    def validate_strength(cls, value: str) -> str:
        if value not in {"light", "moderate", "strong"}:
            raise ValueError(
                "strength must be one of: light, moderate, strong."
            )
        return value

    @field_validator("protected_terms")
    @classmethod
    def validate_protected_terms(cls, value: list[str]) -> list[str]:
        if len(value) > 200:
            raise ValueError(
                "protected_terms must contain at most 200 terms."
            )
        for term in value:
            if not term or term.isspace():
                raise ValueError(
                    "Each protected term must be non-empty and contain non-whitespace characters."
                )
        return value


class RewriteRequest(BaseModel):
    text: str = Field(description="The text to suggest rewrites for.")
    options: RewriteOptions = Field(default_factory=RewriteOptions)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return validate_text_value(value)


class SuggestionModel(BaseModel):
    id: str
    rule_id: str
    start: int
    end: int
    original: str
    replacement: str
    explanation: str
    confidence: str
    meaning_risk: bool
    warnings: list[dict[str, str]]


class UnchangedSentenceModel(BaseModel):
    start: int
    end: int
    reason: str


class ProtectedSpanModel(BaseModel):
    start: int
    end: int
    kind: str


class DroppedSuggestionModel(BaseModel):
    rule_id: str
    reason: str


class RewriteResponse(BaseModel):
    suggestions: list[SuggestionModel]
    unchanged_sentences: list[UnchangedSentenceModel]
    protected_spans: list[ProtectedSpanModel]
    dropped_suggestions: list[DroppedSuggestionModel]
    processing_ms: int


class ApplySuggestionModel(BaseModel):
    id: str
    start: int
    end: int
    replacement: str
    original: str | None = None


class ApplyRequest(BaseModel):
    text: str = Field(description="The original text the suggestions refer to.")
    suggestions: list[ApplySuggestionModel] = Field(default_factory=list)
    accepted_ids: list[str] = Field(default_factory=list)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return validate_text_value(value)


class ApplyResponse(BaseModel):
    text: str
    applied: list[str]
    skipped: list[str]


class CompareRequest(BaseModel):
    original: str = Field(description="The original text.")
    revised: str = Field(description="The revised text.")

    @field_validator("original")
    @classmethod
    def validate_original(cls, value: str) -> str:
        return validate_text_value(value)

    # The revised text may be empty: the compare endpoint reports the full
    # deletion, which is a valid (if unusual) revision.


class MeaningChecksModel(BaseModel):
    """API-shaped wrapper for the core :class:`~app.core.diff.MeaningChecks`."""

    numbers_preserved: bool
    protected_terms_preserved: bool
    negations_preserved: bool
    warnings: list[str]


class CompareResponse(BaseModel):
    diff: list[DiffOp]
    meaning_checks: MeaningChecksModel
