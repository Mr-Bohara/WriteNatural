"""Meaning-risk trigger tests (TESTING_STRATEGY.md section 5.6).

Each of the six triggers has at least one test that proves its warning appears,
plus negative cases so a clean suggestion stays warning-free.
"""

from __future__ import annotations

from app.core.safety_checks import evaluate_suggestion


def codes(text: str, start: int, end: int, replacement: str, confidence: str = "high"):
    return [
        warning.code
        for warning in evaluate_suggestion(
            text, start, end, replacement, confidence=confidence
        )
    ]


def whole(text: str, replacement: str, confidence: str = "high"):
    return codes(text, 0, len(text), replacement, confidence)


def test_clean_suggestion_has_no_warnings() -> None:
    text = "The team met early to review the draft."
    assert codes(text, text.index("early"), text.index("early") + 5, "soon") == []


def test_trigger_1_protected_number_changed() -> None:
    text = "We sold 42 units."
    assert whole(text, "We sold 43 units.") == ["protected_content_changed"]


def test_trigger_1_protected_number_moved() -> None:
    text = "We sold 42 and 43 units."
    warnings = whole(text, "We sold 43 and 42 units.")

    assert warnings == ["protected_content_moved"]


def test_trigger_1_protected_quotation_removed() -> None:
    text = 'She said "we will vote" and left.'
    assert "protected_content_changed" in whole(text, "She spoke and left.")


def test_trigger_1_unchanged_protected_number_does_not_warn() -> None:
    text = "We sold 42 units last week."
    assert whole(text, "We sold 42 units this week.") == []


def test_trigger_2_negation_added() -> None:
    text = "This change is safe."
    assert whole(text, "This change is not safe.") == ["negation_changed"]


def test_trigger_2_negation_removed() -> None:
    text = "The team did not finish the report."
    assert whole(text, "The team finished the report.") == ["negation_changed"]


def test_trigger_2_contraction_counts_as_negation() -> None:
    text = "The team didn't finish the report."
    assert whole(text, "The team did finish the report.") == ["negation_changed"]


def test_trigger_3_quantifier_changed() -> None:
    text = "All staff must attend the meeting."
    warnings = whole(text, "Some staff must attend the meeting.")

    assert warnings == ["quantifier_or_modal_changed"]


def test_trigger_3_modal_changed() -> None:
    text = "We must finish the report today."
    warnings = whole(text, "We should finish the report today.")

    assert warnings == ["quantifier_or_modal_changed"]


def test_trigger_3_unchanged_modal_does_not_warn() -> None:
    text = "We must finish the report today."
    assert whole(text, "Today we must finish the report.") == []


def test_trigger_4_conjunction_swapped() -> None:
    text = "The plan is slow but safe."
    warnings = whole(text, "The plan is slow because it is safe.")

    assert warnings == ["conjunction_changed"]


def test_trigger_4_connector_removed() -> None:
    text = "The plan is slow although it is safe."
    warnings = whole(text, "The plan is slow and it is safe.")

    assert warnings == ["conjunction_changed"]


def test_trigger_4_connector_added_to_plain_phrase_does_not_warn() -> None:
    """``due to the fact that`` -> ``because`` is a curated equivalence (DEC-041)."""
    text = "Due to the fact that it rained, we stayed inside."
    assert whole(text, "Because it rained, we stayed inside.") == []


def test_trigger_5_pronoun_after_split() -> None:
    text = "The site was checked before the launch, and it was cleared for use."
    start = text.index(", and")
    warnings = codes(
        text, start, len(text), ". It was cleared for use.", confidence="medium"
    )

    assert warnings == ["pronoun_reference_risk"]


def test_trigger_5_named_subject_after_split_does_not_warn() -> None:
    text = "The site was checked before the launch, and the team cleared it for use."
    start = text.index(", and")
    warnings = codes(
        text, start, len(text), ". The team cleared it for use.", confidence="medium"
    )

    assert warnings == []


def test_trigger_5_pronoun_without_a_new_boundary_does_not_warn() -> None:
    text = "The site was checked, and it was cleared."
    start = text.index("and")
    warnings = codes(text, start, len(text), "and the team cleared it.")

    assert warnings == []


def test_trigger_6_low_confidence() -> None:
    text = "The team met early."
    assert codes(text, text.index("early"), text.index("early") + 5, "soon", "low") == [
        "low_confidence"
    ]


def test_medium_and_high_confidence_do_not_warn() -> None:
    text = "The team met early."
    span = (text.index("early"), text.index("early") + 5)

    assert codes(text, *span, "soon", "medium") == []
    assert codes(text, *span, "soon", "high") == []


def test_all_applicable_triggers_are_reported_in_documented_order() -> None:
    text = "All staff must not change 42 values."
    warnings = whole(text, "Some staff should change 43 values.")
    expected = [
        "protected_content_changed",
        "negation_changed",
        "quantifier_or_modal_changed",
    ]

    assert warnings == [code for code in expected if code in warnings]
    assert warnings == expected


def test_warning_messages_are_plain_english() -> None:
    warnings = evaluate_suggestion(
        "We sold 42 units.", 0, 16, "We sold 43 units.", confidence="high"
    )

    assert warnings
    assert warnings[0].message.startswith("A number, date, name")
