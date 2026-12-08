"""Rewrite and apply endpoints (build step 4).

Two services back these endpoints: `rewrite_service.rewrite_text` produces the
suggestions payload; `rewrite_service.apply_suggestions` computes the final text
from the original plus accepted suggestion ids.

The contract shapes are defined in `app.schemas.rewrite`. Two shapes are filled
in where the contract leaves them open and both are recorded in DECISIONS.md
(DEC-042):

1. A warning is `{"code", "message"}` so a client can test the exact trigger
   code and show the human message.
2. `POST /api/v1/rewrite/apply` accepts an optional `original` on each supplied
   suggestion. When the client sends it, the service verifies the text still
   matches at the offsets and skips the suggestion as stale otherwise — which
   is the behaviour the contract requires, even though the contract example
   request has no such field.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter

from app.schemas.rewrite import (
    ApplyRequest,
    ApplyResponse,
    ApplySuggestionModel,
    CompareRequest,
    CompareResponse,
    MeaningChecksModel,
    RewriteOptions,
    RewriteRequest,
    RewriteResponse,
    SuggestionModel,
    UnchangedSentenceModel,
    ProtectedSpanModel,
    DroppedSuggestionModel,
)
from app.services.rewrite_service import rewrite_text, apply_suggestions, AcceptedSuggestion
from app.services.compare_service import compare_documents

logger = logging.getLogger("writenatural")

router = APIRouter()


@router.post(
    "/rewrite",
    response_model=RewriteResponse,
    response_model_exclude_unset=True,
)
def rewrite(request: RewriteRequest) -> RewriteResponse:
    """Produce suggestions for `text`. Never returns a replaced text."""
    result = rewrite_text(
        request.text,
        user_terms=request.options.protected_terms,
        strength=request.options.strength,
    )

    return RewriteResponse(
        suggestions=[
            SuggestionModel(
                id=s.id,
                rule_id=s.rule_id,
                start=s.start,
                end=s.end,
                original=s.original,
                replacement=s.replacement,
                explanation=s.explanation,
                confidence=s.confidence,
                meaning_risk=s.meaning_risk,
                warnings=[{"code": w.code, "message": w.message} for w in s.warnings],
            )
            for s in result.suggestions
        ],
        unchanged_sentences=[
            UnchangedSentenceModel(
                start=us.start,
                end=us.end,
                reason=us.reason,
            )
            for us in result.unchanged_sentences
        ],
        protected_spans=[
            ProtectedSpanModel(
                start=p.start,
                end=p.end,
                kind=p.kind,
            )
            for p in result.protected_spans
        ],
        dropped_suggestions=[
            DroppedSuggestionModel(
                rule_id=ds.rule_id,
                reason=ds.reason,
            )
            for ds in result.dropped_suggestions
        ],
        processing_ms=result.processing_ms,
    )


@router.post(
    "/rewrite/apply",
    response_model=ApplyResponse,
    response_model_exclude_unset=True,
)
def rewrite_apply(request: ApplyRequest) -> ApplyResponse:
    """Compute the final text from the original plus accepted suggestion ids."""
    applied = apply_suggestions(
        request.text,
        [
            AcceptedSuggestion(
                id=item.id,
                start=item.start,
                end=item.end,
                replacement=item.replacement,
                original=item.original,
            )
            for item in request.suggestions
        ],
        list(request.accepted_ids),
    )

    return ApplyResponse(
        text=applied.text,
        applied=list(applied.applied),
        skipped=list(applied.skipped),
    )


@router.post(
    "/compare",
    response_model=CompareResponse,
    response_model_exclude_unset=True,
)
def rewrite_compare(request: CompareRequest) -> CompareResponse:
    """Word-level diff between two texts plus the automated meaning checks."""
    result = compare_documents(request.original, request.revised)

    return CompareResponse(
        diff=list(result.diff),
        meaning_checks=MeaningChecksModel(
            numbers_preserved=result.meaning_checks.numbers_preserved,
            protected_terms_preserved=result.meaning_checks.protected_terms_preserved,
            negations_preserved=result.meaning_checks.negations_preserved,
            warnings=list(result.meaning_checks.warnings),
        ),
    )
