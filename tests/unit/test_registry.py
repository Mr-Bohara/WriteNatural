"""Registry tests: registration, ordering and rule-failure isolation (NFR-005)."""

from __future__ import annotations

from app.core.findings import Finding
from app.core.registry import (
    AnalysisContext,
    RuleRegistry,
    build_default_registry,
)
from app.core.tokenizer import tokenize


def context(text: str) -> AnalysisContext:
    return AnalysisContext(text=text, tokens=tokenize(text))


def good_rule(_: AnalysisContext) -> list[Finding]:
    return [
        Finding(
            rule_id="test.good",
            category="style",
            severity="info",
            start=0,
            end=3,
            snippet="The",
            message="ok",
        )
    ]


def raising_rule(_: AnalysisContext) -> list[Finding]:
    raise RuntimeError("rule bug that must never reach the client")


def test_default_registry_registers_every_phase_three_rule() -> None:
    ids = [rule.rule_id for rule in build_default_registry().rules]

    assert ids == [
        "repetition.adjacent_word",
        "repetition.nearby_word",
        "repetition.sentence_opening",
        "structure.long_sentence",
        "structure.run_on",
    ]


def test_duplicate_rule_id_raises() -> None:
    registry = RuleRegistry()
    registry.register("test.good", "style", good_rule)

    try:
        registry.register("test.good", "style", good_rule)
    except ValueError:
        pass
    else:  # pragma: no cover - the test fails loudly if no error is raised
        raise AssertionError("duplicate rule id was accepted")


def test_raising_rule_is_skipped_and_other_rules_still_run() -> None:
    registry = RuleRegistry()
    registry.register("test.good", "style", good_rule)
    registry.register("test.broken", "style", raising_rule)

    findings, skipped = registry.run(context("The cat sat."))

    assert [finding.rule_id for finding in findings] == ["test.good"]
    assert skipped == ["test.broken"]


def test_rule_with_invalid_span_is_skipped() -> None:
    def bad_span(_: AnalysisContext) -> list[Finding]:
        return [
            Finding(
                rule_id="test.bad_span",
                category="style",
                severity="info",
                start=100,
                end=200,
                snippet="nowhere",
                message="bad",
            )
        ]

    registry = RuleRegistry()
    registry.register("test.good", "style", good_rule)
    registry.register("test.bad_span", "style", bad_span)

    findings, skipped = registry.run(context("The cat sat."))

    assert [finding.rule_id for finding in findings] == ["test.good"]
    assert skipped == ["test.bad_span"]


def test_rule_returning_non_finding_is_skipped() -> None:
    def wrong_type(_: AnalysisContext):  # type: ignore[no-untyped-def]
        return ["not a finding"]

    registry = RuleRegistry()
    registry.register("test.wrong_type", "style", wrong_type)  # type: ignore[arg-type]

    findings, skipped = registry.run(context("Text."))

    assert findings == []
    assert skipped == ["test.wrong_type"]
