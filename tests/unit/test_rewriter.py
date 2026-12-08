"""Rewriter pipeline tests: protected guard, overlaps, warnings, isolation."""

from __future__ import annotations

from app.core.rewriter import generate_suggestions
from app.rules.rewrite_rules import (
    RegisteredRewriteRule,
    RewriteCandidate,
    RewriteContext,
    build_default_rewrite_rules,
)
from app.services.rewrite_service import AcceptedSuggestion, apply_suggestions


def candidate(
    text: str,
    snippet: str,
    replacement: str,
    *,
    rule_id: str = "test.rule",
    confidence: str = "high",
) -> RewriteCandidate:
    start = text.index(snippet)
    return RewriteCandidate(
        rule_id=rule_id,
        start=start,
        end=start + len(snippet),
        original=snippet,
        replacement=replacement,
        explanation="test candidate",
        confidence=confidence,
    )


def rule(rule_id: str, text: str, *candidates: RewriteCandidate) -> RegisteredRewriteRule:
    owned = [
        RewriteCandidate(
            rule_id=rule_id,
            start=candidate.start,
            end=candidate.end,
            original=candidate.original,
            replacement=candidate.replacement,
            explanation=candidate.explanation,
            confidence=candidate.confidence,
        )
        for candidate in candidates
    ]

    def produce(context: RewriteContext) -> list[RewriteCandidate]:
        assert context.text == text
        return list(owned)

    return RegisteredRewriteRule(rule_id, produce)


def test_basic_suggestion_is_returned_with_its_identity() -> None:
    text = "The team met early in order to review the draft."
    result = generate_suggestions(text)

    assert len(result.suggestions) == 1
    suggestion = result.suggestions[0]
    assert suggestion.id == "s_001"
    assert suggestion.rule_id == "rewrite.wordy_phrase"
    assert suggestion.original == "in order to"
    assert suggestion.replacement == "to"
    assert suggestion.confidence == "high"
    assert suggestion.meaning_risk is False
    assert suggestion.warnings == ()
    assert text[suggestion.start : suggestion.end] == suggestion.original
    assert result.unchanged_sentences == ()
    assert result.dropped_suggestions == ()


def test_sentences_with_protected_content_are_left_unchanged() -> None:
    text = "The report cost $50 in order to print, and the team paid later."
    result = generate_suggestions(text)

    assert result.suggestions == ()
    assert len(result.unchanged_sentences) == 1
    assert "number" in result.unchanged_sentences[0].reason
    assert [dropped.reason for dropped in result.dropped_suggestions] == ["protected"]


def test_every_protected_kind_guards_its_sentence() -> None:
    samples = {
        "number": "The team counted 42 rows in order to check the sheet.",
        "date": "The team met on 12 March 2025 in order to plan the day.",
        "quoted": 'The chair said "we will vote" in order to end the debate.',
        "url": "The team read https://example.com/setup in order to start the work.",
        "email": "The team wrote to a@b.com in order to ask for the file.",
        "code": "The team ran `print(x)` in order to check the output.",
        "camelcase": "The team started FastAPI in order to serve requests.",
        "allcaps": "The team checked HTTP in order to confirm the status.",
    }
    for kind, text in samples.items():
        result = generate_suggestions(text)
        assert result.suggestions == (), kind
        assert len(result.unchanged_sentences) == 1, kind
        assert kind in result.unchanged_sentences[0].reason


def test_user_protected_term_guards_a_sentence() -> None:
    text = "Maria Gonzalez wrote the summary in order to help the team."
    result = generate_suggestions(text, user_terms=["Maria Gonzalez"])

    assert result.suggestions == ()
    assert result.unchanged_sentences
    assert "term" in result.unchanged_sentences[0].reason


def test_protected_span_is_reported_even_without_a_suggestion() -> None:
    result = generate_suggestions("The team counted 42 rows.")

    assert result.suggestions == ()
    assert [(span.kind) for span in result.protected_spans] == ["number"]
    assert result.unchanged_sentences == ()


def test_deterministic_output_for_the_same_input() -> None:
    text = "In order to win, we trained. We trained in the morning."
    first = generate_suggestions(text, strength="moderate")
    second = generate_suggestions(text, strength="moderate")

    assert first == second


def test_overlap_keeps_the_higher_confidence_suggestion() -> None:
    text = "We met in order to plan the day."
    medium = candidate(text, "in order to", "so we could", confidence="medium")
    high = candidate(text, "in order to", "to", confidence="high")
    rules = (
        rule("test.medium", text, medium),
        rule("test.high", text, high),
    )

    result = generate_suggestions(text, rules=rules)

    assert [(s.rule_id, s.replacement) for s in result.suggestions] == [
        ("test.high", "to")
    ]
    assert [(d.rule_id, d.reason) for d in result.dropped_suggestions] == [
        ("test.medium", "overlap")
    ]


def test_overlap_keeps_high_confidence_even_when_it_starts_later() -> None:
    text = "We met in order to plan the day."
    early_medium = candidate(
        text, "We met in order", "We gathered to", confidence="medium"
    )
    later_high = candidate(text, "in order to", "to", confidence="high")
    rules = (
        rule("test.medium", text, early_medium),
        rule("test.high", text, later_high),
    )

    result = generate_suggestions(text, rules=rules)

    assert [s.rule_id for s in result.suggestions] == ["test.high"]


def test_accepted_suggestions_never_overlap() -> None:
    text = "We met in order to plan the day."
    first = candidate(text, "We met", "We gathered")
    second = candidate(text, "met in order to", "gathered to")
    result = generate_suggestions(
        text, rules=(rule("test.a", text, first), rule("test.b", text, second))
    )

    suggestions = result.suggestions
    for before, after in zip(suggestions, suggestions[1:]):
        assert before.end <= after.start


def test_failing_rule_is_isolated_and_reported() -> None:
    text = "We met in order to plan the day."

    def explode(context: RewriteContext) -> list[RewriteCandidate]:
        raise RuntimeError("boom")

    rules = (
        RegisteredRewriteRule("test.explode", explode),
        rule("test.working", text, candidate(text, "in order to", "to")),
    )
    result = generate_suggestions(text, rules=rules)

    assert [s.rule_id for s in result.suggestions] == ["test.working"]
    assert [(d.rule_id, d.reason) for d in result.dropped_suggestions] == [
        ("test.explode", "rule_error")
    ]


def test_invalid_span_is_dropped_not_published() -> None:
    text = "We met in order to plan the day."
    broken = RewriteCandidate(
        rule_id="test.broken",
        start=0,
        end=len(text) + 40,
        original=text,
        replacement="x",
        explanation="broken",
        confidence="high",
    )
    result = generate_suggestions(text, rules=(rule("test.broken", text, broken),))

    assert result.suggestions == ()
    assert [(d.rule_id, d.reason) for d in result.dropped_suggestions] == [
        ("test.broken", "invalid_span")
    ]


def test_meaning_warning_is_attached_and_sets_the_flag() -> None:
    text = "This change is safe."
    rules = (
        rule(
            "test.negation",
            text,
            candidate(text, "is safe", "is not safe"),
        ),
    )
    result = generate_suggestions(text, rules=rules)

    suggestion = result.suggestions[0]
    assert suggestion.meaning_risk is True
    assert [warning.code for warning in suggestion.warnings] == ["negation_changed"]


def test_low_confidence_suggestion_always_carries_the_warning() -> None:
    text = (
        "We collected the water samples in the morning. "
        "We collected the soil samples in the morning. "
        "We collected the air samples in the morning."
    )
    result = generate_suggestions(text)

    suggestion = result.suggestions[0]
    assert suggestion.rule_id == "rewrite.vary_opening"
    assert suggestion.confidence == "low"
    assert suggestion.meaning_risk is True
    assert [warning.code for warning in suggestion.warnings] == ["low_confidence"]


def test_suggestions_are_ordered_by_start_with_sequential_ids() -> None:
    text = "Prior to the vote, the team met in order to review the plan and with regard to the budget."
    result = generate_suggestions(text)

    assert [suggestion.start for suggestion in result.suggestions] == sorted(
        suggestion.start for suggestion in result.suggestions
    )
    assert [suggestion.id for suggestion in result.suggestions] == [
        "s_001",
        "s_002",
        "s_003",
    ]


def test_strength_light_does_not_split_and_moderate_does() -> None:
    text = (
        "The research team collected water samples from the river every morning "
        "before sunrise; the lab then measured the temperature and the oxygen "
        "level of each sample and recorded the results in a shared spreadsheet."
    )

    light = generate_suggestions(text, strength="light")
    moderate = generate_suggestions(text, strength="moderate")

    assert light.suggestions == ()
    assert [s.rule_id for s in moderate.suggestions] == ["rewrite.split_sentence"]


def test_unicode_offsets_are_code_points_and_apply_exactly() -> None:
    text = "Café 😀 owners met in order to plan. The plan was simple."
    result = generate_suggestions(text)

    suggestion = result.suggestions[0]
    assert text[suggestion.start : suggestion.end] == "in order to"

    applied = apply_suggestions(
        text,
        [
            AcceptedSuggestion(
                id=suggestion.id,
                start=suggestion.start,
                end=suggestion.end,
                replacement=suggestion.replacement,
                original=suggestion.original,
            )
        ],
        [suggestion.id],
    )
    assert applied.text == "Café 😀 owners met to plan. The plan was simple."


def test_empty_text_produces_an_empty_result() -> None:
    result = generate_suggestions("")

    assert result.suggestions == ()
    assert result.unchanged_sentences == ()
    assert result.protected_spans == ()


def test_default_rules_are_used_when_none_are_supplied() -> None:
    text = "The team met early in order to review the draft."
    result = generate_suggestions(text, rules=build_default_rewrite_rules())

    assert len(result.suggestions) == 1
