"""Rule-level tests for build step 4: one rule at a time, no API involved."""

from __future__ import annotations

from app.core.tokenizer import tokenize
from app.rules.rewrite_rules import (
    WORDY_PHRASES,
    RewriteContext,
    RewriteThresholds,
    build_default_rewrite_rules,
    repeated_opening_candidates,
    split_sentence_candidates,
    wordy_phrase_candidates,
)

LONG_SENTENCE = (
    "The research team collected water samples from the river every morning "
    "before sunrise; the lab then measured the temperature and the oxygen level "
    "of each sample and recorded the results in a shared spreadsheet."
)
COMMA_AND_SENTENCE = (
    "The research team collected water samples from the river every morning "
    "before sunrise, and the lab then measured the temperature and the oxygen "
    "level of each sample and recorded the results in a shared spreadsheet."
)


def context(text: str, strength: str = "light") -> RewriteContext:
    return RewriteContext(
        text=text,
        tokens=tokenize(text),
        strength=strength,
        thresholds=RewriteThresholds(),
    )


def test_every_wordy_phrase_entry_fires() -> None:
    for entry in WORDY_PHRASES:
        text = f"The team worked {entry.phrase} improve the result."
        candidates = wordy_phrase_candidates(context(text))

        assert len(candidates) == 1, entry.phrase
        candidate = candidates[0]
        assert candidate.original.casefold() == entry.phrase
        assert candidate.replacement == entry.replacement
        assert candidate.confidence == entry.confidence
        assert candidate.rule_id == "rewrite.wordy_phrase"


def test_wordy_phrase_is_case_insensitive() -> None:
    candidates = wordy_phrase_candidates(context("We met IN ORDER TO plan the day."))

    assert len(candidates) == 1
    assert candidates[0].original == "IN ORDER TO"
    assert candidates[0].replacement == "to"


def test_wordy_phrase_at_sentence_start_is_capitalized() -> None:
    candidates = wordy_phrase_candidates(context("In order to win, we trained."))

    assert candidates[0].replacement == "To"
    assert candidates[0].start == 0


def test_wordy_phrase_mid_sentence_stays_lowercase() -> None:
    candidates = wordy_phrase_candidates(context("We trained in order to win."))

    assert candidates[0].replacement == "to"


def test_wordy_phrase_needs_word_boundaries() -> None:
    assert wordy_phrase_candidates(context("We drove in order towards the coast.")) == []
    assert wordy_phrase_candidates(context("The prior toaster was replaced.")) == []


def test_wordy_phrase_reports_offsets_that_slice_the_text() -> None:
    text = "The team met early in order to review the draft."
    candidate = wordy_phrase_candidates(context(text))[0]

    assert text[candidate.start : candidate.end] == candidate.original


def test_plain_prose_produces_no_wordy_candidate() -> None:
    assert wordy_phrase_candidates(context("The cat sat on the warm mat.")) == []


def test_two_occurrences_produce_two_candidates() -> None:
    text = "Prior to the vote, we met prior to the review."
    candidates = wordy_phrase_candidates(context(text))

    assert len(candidates) == 2
    assert candidates[0].start < candidates[1].start


def test_split_sentence_is_off_in_light_strength() -> None:
    assert split_sentence_candidates(context(LONG_SENTENCE, "light")) == []


def test_split_sentence_at_semicolon() -> None:
    candidates = split_sentence_candidates(context(LONG_SENTENCE, "moderate"))

    assert len(candidates) == 1
    candidate = candidates[0]
    assert candidate.confidence == "high"
    assert candidate.original.startswith("; the lab then measured")
    assert candidate.replacement.startswith(". The lab then measured")
    assert candidate.start > 0


def test_split_sentence_at_comma_and() -> None:
    candidates = split_sentence_candidates(context(COMMA_AND_SENTENCE, "moderate"))

    assert len(candidates) == 1
    candidate = candidates[0]
    assert candidate.confidence == "medium"
    assert candidate.original.startswith(", and the lab")
    assert candidate.replacement.startswith(". The lab")
    assert candidate.replacement.endswith("spreadsheet.")


def test_split_does_not_apply_to_a_sentence_at_the_word_guideline() -> None:
    words = " ".join(["word"] * 30) + "."
    text = words
    assert tokenize(text).sentences[0].word_count == 30
    assert split_sentence_candidates(context(text, "moderate")) == []


def test_split_needs_long_enough_clauses() -> None:
    text = (
        "The team collected water samples from the river every morning before "
        "sunrise and then measured the temperature of every single sample in the "
        "shared laboratory with the senior researcher, and we met."
    )
    assert tokenize(text).sentences[0].word_count > 30
    assert split_sentence_candidates(context(text, "moderate")) == []


def test_split_skips_a_quoted_first_clause() -> None:
    text = (
        'The chair said "we will vote tomorrow morning" and then asked the team '
        "to review the plan carefully; the committee then measured the budget and "
        "recorded the results in a shared file before the final meeting ended."
    )
    assert split_sentence_candidates(context(text, "moderate")) == []


def test_split_never_starts_a_sentence_with_a_digit() -> None:
    text = (
        "The team collected water samples from the river every morning before "
        "sunrise and then measured the temperature of every single sample in the "
        "shared laboratory, and 3 people signed the final report."
    )
    assert split_sentence_candidates(context(text, "moderate")) == []


def test_repeated_opening_moves_a_trailing_time_phrase() -> None:
    text = (
        "We collected the water samples in the morning. "
        "We collected the soil samples in the morning. "
        "We collected the air samples in the morning."
    )
    candidates = repeated_opening_candidates(context(text))

    assert len(candidates) == 1
    candidate = candidates[0]
    assert candidate.confidence == "low"
    assert candidate.original == "We collected the air samples in the morning."
    assert candidate.replacement == "In the morning, we collected the air samples."


def test_repeated_opening_needs_three_sentences() -> None:
    text = (
        "We collected the water samples in the morning. "
        "We collected the soil samples in the morning."
    )
    assert repeated_opening_candidates(context(text)) == []


def test_repeated_opening_without_a_trailing_phrase_is_left_alone() -> None:
    text = (
        "The team reviewed the plan carefully. "
        "The team reviewed the budget carefully. "
        "The team reviewed the schedule carefully."
    )
    assert repeated_opening_candidates(context(text)) == []


def test_repeated_opening_only_varies_the_last_sentence_of_a_longer_run() -> None:
    text = (
        "We collected the water samples in the morning. "
        "We collected the soil samples in the morning. "
        "We collected the air samples in the morning. "
        "We collected the plant samples in the morning."
    )
    candidates = repeated_opening_candidates(context(text))

    assert len(candidates) == 1
    assert candidates[0].original.startswith("We collected the plant samples")


def test_default_rule_list_is_complete_and_unique() -> None:
    rules = build_default_rewrite_rules()

    assert [rule.rule_id for rule in rules] == [
        "rewrite.wordy_phrase",
        "rewrite.split_sentence",
        "rewrite.vary_opening",
    ]
    assert len({rule.rule_id for rule in rules}) == len(rules)
