"""Analyze endpoint. Router only: no analysis logic lives here."""

from __future__ import annotations

from fastapi import APIRouter

from app.schemas.analysis import (
    AnalyzeRequest,
    AnalyzeResponse,
    FindingModel,
    ReadabilityModel,
    StatisticsModel,
)
from app.services.analysis_service import analyze_text

router = APIRouter(tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze the submitted text and return the contract shape."""
    result = analyze_text(request.text)

    return AnalyzeResponse(
        statistics=StatisticsModel(
            characters=result.statistics.characters,
            words=result.statistics.words,
            sentences=result.statistics.sentences,
            paragraphs=result.statistics.paragraphs,
            avg_words_per_sentence=result.statistics.avg_words_per_sentence,
        ),
        readability=ReadabilityModel(
            flesch_reading_ease=result.readability.flesch_reading_ease,
            flesch_kincaid_grade=result.readability.flesch_kincaid_grade,
            method_note=result.readability.method_note,
        ),
        findings=[
            FindingModel(
                id=f"f_{index:03d}",
                rule_id=finding.rule_id,
                category=finding.category,  # type: ignore[arg-type]
                severity=finding.severity,  # type: ignore[arg-type]
                start=finding.start,
                end=finding.end,
                snippet=finding.snippet,
                message=finding.message,
                suggestion=finding.suggestion,
            )
            for index, finding in enumerate(result.findings, start=1)
        ],
        skipped_rules=list(result.skipped_rules),
        processing_ms=result.processing_ms,
    )
