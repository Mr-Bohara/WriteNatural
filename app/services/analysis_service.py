"""Analysis use-case: tokenize once, count, score, run rules (FR-010–FR-014).

Documents at or below the chunk threshold are analyzed in one pass. Longer
documents are split into paragraph-aligned chunks (ARCHITECTURE.md section 5):
a chunk starts and ends on a paragraph or sentence boundary, never inside a
sentence. Rules run per chunk and every finding offset is shifted back by the
chunk start, so the client always sees offsets into the full submitted text.

Statistics and readability are computed once for the whole document, so
chunking cannot change a count or a score.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, replace
from time import perf_counter

from app.config import Settings, settings
from app.core.findings import Finding
from app.core.protected import find_protected_spans
from app.core.readability import ReadabilityScores, compute_readability
from app.core.registry import (
    AnalysisContext,
    RuleRegistry,
    RuleThresholds,
    build_default_registry,
)
from app.core.statistics import TextStatistics, compute_statistics
from app.core.tokenizer import TokenizedText, tokenize

logger = logging.getLogger("writenatural")


@dataclass(frozen=True)
class AnalysisResult:
    """Everything the analyze endpoint needs, in core terms."""

    statistics: TextStatistics
    readability: ReadabilityScores
    findings: tuple[Finding, ...]
    skipped_rules: tuple[str, ...]
    processing_ms: int


def thresholds_from_settings(config: Settings) -> RuleThresholds:
    """Copy the approved thresholds into the core value object."""
    return RuleThresholds(
        repetition_window=config.repetition_window,
        repeated_opening_words=config.repeated_opening_words,
        repeated_opening_min_sentences=config.repeated_opening_min_sentences,
        long_sentence_words=config.long_sentence_words,
        run_on_words=config.run_on_words,
        run_on_min_clauses=config.run_on_min_clauses,
    )


def plan_chunks(tokens: TokenizedText, max_words: int) -> list[tuple[int, int]]:
    """Split a tokenized document into spans of at most ``max_words`` words.

    Paragraphs are kept whole when they fit. An oversized paragraph is split at
    sentence boundaries, and an oversized sentence is left intact as its own
    chunk (a sentence is never cut in half, even above the threshold).
    """
    units: list[tuple[int, int, int]] = []

    for paragraph in tokens.paragraphs:
        paragraph_sentences = [
            sentence
            for sentence in tokens.sentences
            if sentence.start >= paragraph.start and sentence.end <= paragraph.end
        ]
        paragraph_words = sum(sentence.word_count for sentence in paragraph_sentences)
        if paragraph_words == 0:
            continue
        if paragraph_words <= max_words:
            units.append((paragraph.start, paragraph.end, paragraph_words))
        else:
            units.extend(
                (sentence.start, sentence.end, sentence.word_count)
                for sentence in paragraph_sentences
                if sentence.word_count
            )

    chunks: list[tuple[int, int]] = []
    chunk_start: int | None = None
    chunk_end = 0
    chunk_words = 0

    for start, end, words in units:
        if chunk_start is not None and chunk_words + words > max_words:
            chunks.append((chunk_start, chunk_end))
            chunk_start = None
            chunk_words = 0
        if chunk_start is None:
            chunk_start = start
        chunk_end = end
        chunk_words += words

    if chunk_start is not None:
        chunks.append((chunk_start, chunk_end))
    return chunks


def _context(
    text: str,
    tokens: TokenizedText,
    user_terms: tuple[str, ...],
    thresholds: RuleThresholds,
) -> AnalysisContext:
    return AnalysisContext(
        text=text,
        tokens=tokens,
        protected_spans=tuple(find_protected_spans(text, user_terms)),
        user_terms=user_terms,
        thresholds=thresholds,
    )


def _run_rules(
    text: str,
    tokens: TokenizedText,
    user_terms: tuple[str, ...],
    thresholds: RuleThresholds,
    registry: RuleRegistry,
    chunk_words: int,
) -> tuple[list[Finding], list[str]]:
    """Run the registry once, or once per chunk with offsets mapped back."""
    if tokens.word_count <= chunk_words:
        return registry.run(_context(text, tokens, user_terms, thresholds))

    findings: list[Finding] = []
    skipped: set[str] = set()

    for chunk_start, chunk_end in plan_chunks(tokens, chunk_words):
        chunk_text = text[chunk_start:chunk_end]
        chunk_tokens = tokenize(chunk_text)
        chunk_findings, chunk_skipped = registry.run(
            _context(chunk_text, chunk_tokens, user_terms, thresholds)
        )
        findings.extend(
            replace(
                finding,
                start=finding.start + chunk_start,
                end=finding.end + chunk_start,
            )
            for finding in chunk_findings
        )
        skipped.update(chunk_skipped)

    return findings, sorted(skipped)


def analyze_text(
    text: str,
    *,
    user_terms: tuple[str, ...] = (),
    registry: RuleRegistry | None = None,
    config: Settings = settings,
) -> AnalysisResult:
    """Analyze ``text`` and return counts, scores, findings and timing."""
    started = perf_counter()
    tokens = tokenize(text)
    statistics = compute_statistics(text, tokens)
    readability = compute_readability(text, tokens)

    active_registry = registry or build_default_registry()
    thresholds = thresholds_from_settings(config)
    findings, skipped = _run_rules(
        text,
        tokens,
        tuple(user_terms),
        thresholds,
        active_registry,
        config.chunk_words,
    )
    findings.sort(key=lambda finding: (finding.start, finding.end, finding.rule_id))

    if skipped:
        # Rule ids only: never log user text or exception messages.
        logger.warning("analysis skipped_rules=%d", len(skipped))

    processing_ms = max(0, round((perf_counter() - started) * 1000))
    return AnalysisResult(
        statistics=statistics,
        readability=readability,
        findings=tuple(findings),
        skipped_rules=tuple(skipped),
        processing_ms=processing_ms,
    )
