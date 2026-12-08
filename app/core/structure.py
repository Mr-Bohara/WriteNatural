"""Long-sentence and run-on detection (FR-014).

Both checks are threshold-driven and deliberately conservative:

* **Long sentence** — strictly more words than the configured guideline
  (default 30). One finding per sentence.
* **Run-on candidate** — a sentence at least ``run_on_words`` (default 40) long
  whose clause markers (coordinating/subordinating conjunctions, commas and
  semicolons) reach ``run_on_min_clauses`` (default 4). Labeled "possible"
  because punctuation alone cannot prove a run-on. When this fires, the plain
  long-sentence finding for the same sentence is suppressed to avoid duplicate
  UI entries.

These rules analyze only; they never rewrite or split a sentence (phase 4).
"""

from __future__ import annotations

from app.core.findings import Finding
from app.core.tokenizer import Sentence, TokenizedText

CLAUSE_MARKERS = frozenset(
    """
    and but so because although though while whereas however therefore which
    that since or yet
    """.split()
)


def _clause_marker_count(sentence: Sentence, tokens: TokenizedText) -> int:
    """Count conjunctions plus commas and semicolons in the sentence text."""
    conjunctions = sum(
        1 for word in sentence.words if word.text.casefold() in CLAUSE_MARKERS
    )
    separators = tokens.text.count(",", sentence.start, sentence.end) + tokens.text.count(
        ";", sentence.start, sentence.end
    )
    return conjunctions + separators


def long_sentence_findings(
    tokens: TokenizedText, long_sentence_words: int
) -> list[Finding]:
    """Flag sentences longer than the configured word guideline."""
    findings: list[Finding] = []
    for sentence in tokens.sentences:
        if sentence.word_count <= long_sentence_words:
            continue
        findings.append(
            Finding(
                rule_id="structure.long_sentence",
                category="structure",
                severity="warning",
                start=sentence.start,
                end=sentence.end,
                snippet=_short_snippet(sentence.text),
                message=(
                    f"This sentence is {sentence.word_count} words long, above the "
                    f"{long_sentence_words}-word guideline."
                ),
            )
        )
    return findings


def run_on_findings(
    tokens: TokenizedText,
    run_on_words: int,
    run_on_min_clauses: int,
) -> list[Finding]:
    """Flag very long sentences with many clause markers as possible run-ons."""
    findings: list[Finding] = []
    for sentence in tokens.sentences:
        if sentence.word_count < run_on_words:
            continue
        clauses = _clause_marker_count(sentence, tokens)
        if clauses < run_on_min_clauses:
            continue
        findings.append(
            Finding(
                rule_id="structure.run_on",
                category="structure",
                severity="warning",
                start=sentence.start,
                end=sentence.end,
                snippet=_short_snippet(sentence.text),
                message=(
                    f"This sentence is {sentence.word_count} words long with "
                    f"{clauses} clause markers; it may be a run-on."
                ),
            )
        )
    return findings


def analyze(
    tokens: TokenizedText,
    long_sentence_words: int,
    run_on_words: int,
    run_on_min_clauses: int,
) -> list[Finding]:
    """Run both structure rules, without duplicate findings per sentence."""
    run_ons = run_on_findings(tokens, run_on_words, run_on_min_clauses)
    flagged_ranges = {(finding.start, finding.end) for finding in run_ons}
    longs = [
        finding
        for finding in long_sentence_findings(tokens, long_sentence_words)
        if (finding.start, finding.end) not in flagged_ranges
    ]
    return sorted(
        [*longs, *run_ons], key=lambda finding: (finding.start, finding.end, finding.rule_id)
    )


def _short_snippet(sentence_text: str, limit: int = 80) -> str:
    """Keep a finding snippet readable; the full sentence is at the span."""
    if len(sentence_text) <= limit:
        return sentence_text
    return sentence_text[: limit - 1].rstrip() + "…"
