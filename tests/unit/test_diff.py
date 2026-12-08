"""Word-level diff tests (TESTING_STRATEGY.md sections 5.1 and 5.5)."""

from __future__ import annotations

from app.core.diff import check_meaning, compare_texts, word_diff


def rebuild(original: str, revised: str) -> tuple[str, str]:
    ops = word_diff(original, revised)
    from_original = "".join(op.text for op in ops if op.op in {"equal", "delete"})
    from_revised = "".join(op.text for op in ops if op.op in {"equal", "insert"})
    return from_original, from_revised


def test_identical_texts_produce_one_equal_op() -> None:
    ops = word_diff("The team met.", "The team met.")

    assert [(op.op, op.text) for op in ops] == [("equal", "The team met.")]


def test_replacement_produces_delete_and_insert() -> None:
    ops = word_diff("We went in order to win.", "We went to win.")

    assert [op.op for op in ops] == ["equal", "delete", "equal"]
    assert ops[1].text == "in order "


def test_insertion_is_reported_once() -> None:
    ops = word_diff("We met at noon.", "We met at noon today.")

    assert any(op.op == "insert" and "today" in op.text for op in ops)


def test_reconstruction_is_exact_for_many_pairs() -> None:
    pairs = [
        ("The team met early in order to review the draft.",
         "The team met early to review the draft."),
        ("Café 😀 owners met.", "Café owners met."),
        ("Line one.\r\nLine two.\r\n", "Line one.\r\nLine three.\r\n"),
        ("One sentence only.", ""),
        ("", "A brand new sentence."),
        ("no punctuation here", "no punctuation here either"),
        ('She said "we will vote" and left.', "She spoke and left."),
    ]

    for original, revised in pairs:
        from_original, from_revised = rebuild(original, revised)
        assert from_original == original
        assert from_revised == revised


def test_ops_are_ordered_and_use_known_operations() -> None:
    result = compare_texts("We went in order to win.", "We went to win.")

    assert result.diff
    assert {op.op for op in result.diff} <= {"equal", "insert", "delete"}


def test_meaning_checks_pass_for_a_conservative_rewrite() -> None:
    checks = check_meaning(
        "The team met early in order to review the draft on 12 March 2025.",
        "The team met early to review the draft on 12 March 2025.",
    )

    assert checks.numbers_preserved is True
    assert checks.negations_preserved is True
    assert checks.protected_terms_preserved is True
    assert checks.warnings == ()


def test_meaning_checks_detect_a_changed_number() -> None:
    checks = check_meaning("We sold 42 units.", "We sold 43 units.")

    assert checks.numbers_preserved is False
    assert checks.warnings


def test_meaning_checks_detect_a_removed_negation() -> None:
    checks = check_meaning("This is not safe.", "This is safe.")

    assert checks.negations_preserved is False
    assert any("negation" in warning for warning in checks.warnings)


def test_meaning_checks_detect_a_lost_protected_term() -> None:
    checks = check_meaning(
        "The FastAPI service ran on 12 March 2025.", "The service ran that day."
    )

    assert checks.protected_terms_preserved is False
    assert checks.warnings


def test_comparison_of_a_text_with_itself_is_clean() -> None:
    text = "The team met early to review the draft."
    result = compare_texts(text, text)

    assert [op.op for op in result.diff] == ["equal"]
    assert result.meaning_checks.warnings == ()
