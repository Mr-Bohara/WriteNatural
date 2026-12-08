"""Rule registry with per-rule failure isolation (NFR-005).

Every analysis rule is a pure function of an :class:`AnalysisContext`. The
registry runs them in registration order, catching any exception: a rule that
raises is dropped and its id is returned in ``skipped_rules``. One broken rule
never prevents the others from reporting, and no exception text reaches the
API or the log (it could contain user text).

A rule that returns a finding with an invalid span is treated the same way:
the finding cannot be published, so the rule is skipped rather than leaking a
bad offset to the frontend.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import TypeAlias

from app.core import repetition, structure
from app.core.findings import Finding
from app.core.offsets import validate_span
from app.core.protected import ProtectedSpan
from app.core.tokenizer import TokenizedText

RuleFunction: TypeAlias = Callable[["AnalysisContext"], Sequence[Finding]]


@dataclass(frozen=True)
class RuleThresholds:
    """Rule knobs copied from ``app.config.settings`` by the service.

    Core modules do not import configuration or paths, so they stay free of
    filesystem-adjacent imports and remain trivially unit-testable.
    """

    repetition_window: int = 20
    repeated_opening_words: int = 2
    repeated_opening_min_sentences: int = 3
    long_sentence_words: int = 30
    run_on_words: int = 40
    run_on_min_clauses: int = 4


@dataclass(frozen=True)
class AnalysisContext:
    """Everything a rule may read. No I/O, no global state."""

    text: str
    tokens: TokenizedText
    protected_spans: tuple[ProtectedSpan, ...] = ()
    user_terms: tuple[str, ...] = ()
    thresholds: RuleThresholds = field(default_factory=RuleThresholds)


@dataclass(frozen=True)
class RegisteredRule:
    """One named rule function."""

    rule_id: str
    category: str
    function: RuleFunction


class RuleRegistry:
    """An ordered collection of rules that can be run safely."""

    def __init__(self) -> None:
        self._rules: dict[str, RegisteredRule] = {}

    def register(self, rule_id: str, category: str, function: RuleFunction) -> None:
        """Add a rule; a duplicate id is a programming error and raises."""
        if rule_id in self._rules:
            raise ValueError(f"Rule already registered: {rule_id}")
        self._rules[rule_id] = RegisteredRule(rule_id, category, function)

    @property
    def rules(self) -> tuple[RegisteredRule, ...]:
        return tuple(self._rules.values())

    def run(
        self, context: AnalysisContext
    ) -> tuple[list[Finding], list[str]]:
        """Run every rule, returning findings and the ids that failed."""
        findings: list[Finding] = []
        skipped: list[str] = []

        for rule in self._rules.values():
            try:
                produced = list(rule.function(context))
                for finding in produced:
                    validate_span(context.text, finding.start, finding.end)
            except Exception:
                # Isolation is the point: a rule bug must not break analysis.
                skipped.append(rule.rule_id)
                continue
            findings.extend(produced)

        return findings, skipped


def _adjacent_word_rule(context: AnalysisContext) -> list[Finding]:
    return repetition.adjacent_word_findings(context.tokens)


def _nearby_word_rule(context: AnalysisContext) -> list[Finding]:
    return repetition.nearby_word_findings(
        context.tokens, context.thresholds.repetition_window
    )


def _sentence_opening_rule(context: AnalysisContext) -> list[Finding]:
    return repetition.sentence_opening_findings(
        context.tokens.sentences,
        context.thresholds.repeated_opening_words,
        context.thresholds.repeated_opening_min_sentences,
    )


def _long_sentence_rule(context: AnalysisContext) -> list[Finding]:
    run_on_ranges = {
        (finding.start, finding.end)
        for finding in structure.run_on_findings(
            context.tokens,
            context.thresholds.run_on_words,
            context.thresholds.run_on_min_clauses,
        )
    }
    return [
        finding
        for finding in structure.long_sentence_findings(
            context.tokens, context.thresholds.long_sentence_words
        )
        if (finding.start, finding.end) not in run_on_ranges
    ]


def _run_on_rule(context: AnalysisContext) -> list[Finding]:
    return structure.run_on_findings(
        context.tokens,
        context.thresholds.run_on_words,
        context.thresholds.run_on_min_clauses,
    )


def build_default_registry() -> RuleRegistry:
    """Create the registry with every phase-3 rule registered once."""
    registry = RuleRegistry()
    registry.register("repetition.adjacent_word", "repetition", _adjacent_word_rule)
    registry.register("repetition.nearby_word", "repetition", _nearby_word_rule)
    registry.register("repetition.sentence_opening", "repetition", _sentence_opening_rule)
    registry.register("structure.long_sentence", "structure", _long_sentence_rule)
    registry.register("structure.run_on", "structure", _run_on_rule)
    return registry
