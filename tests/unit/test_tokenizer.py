"""Tokenizer tests: abbreviations, decimals, quotes, ellipses, CRLF, Unicode."""

from __future__ import annotations

import pytest

from app.core.tokenizer import split_paragraph_spans, tokenize


def sentence_texts(text: str) -> list[str]:
    return [sentence.text for sentence in tokenize(text).sentences]


def test_two_sentences_with_exact_offsets() -> None:
    text = "The cat sat. It was good."
    sentences = tokenize(text).sentences

    assert len(sentences) == 2
    assert (sentences[0].start, sentences[0].end) == (0, 12)
    assert (sentences[1].start, sentences[1].end) == (13, 25)
    assert text[sentences[0].start : sentences[0].end] == "The cat sat."


def test_titles_do_not_split_a_sentence() -> None:
    text = "Dr. Smith met Prof. Jones and Mr. Lee at 3 p.m. yesterday."
    assert len(tokenize(text).sentences) == 1


def test_dotted_abbreviations_do_not_split() -> None:
    text = "Use e.g. this one, i.e. the red one, in the U.S. market. Then stop."
    assert sentence_texts(text) == [
        "Use e.g. this one, i.e. the red one, in the U.S. market.",
        "Then stop.",
    ]


def test_decimal_is_not_a_sentence_boundary() -> None:
    text = "The value is 3.5 and 1,200 more. Done."
    sentences = sentence_texts(text)
    assert sentences == ["The value is 3.5 and 1,200 more.", "Done."]


def test_lowercase_word_after_period_is_not_split_as_abbreviation_guess() -> None:
    text = "That costs approx. two dollars. Fine."
    assert sentence_texts(text) == ["That costs approx. two dollars.", "Fine."]


def test_sat_is_not_treated_as_an_abbreviation() -> None:
    # "sat" is a real word, not only Saturday.
    assert sentence_texts("The cat sat. It slept.") == ["The cat sat.", "It slept."]


def test_ellipsis_before_capital_splits_but_mid_sentence_does_not() -> None:
    assert sentence_texts("Wait... maybe not. Then it happened!") == [
        "Wait... maybe not.",
        "Then it happened!",
    ]
    assert sentence_texts("I waited... Then I left.") == ["I waited...", "Then I left."]


def test_closing_quote_belongs_to_the_sentence() -> None:
    text = 'He said "hello." She left.'
    assert sentence_texts(text) == ['He said "hello."', "She left."]


def test_paragraph_break_always_ends_a_sentence() -> None:
    text = "First line\r\n\r\nsecond line. Third."
    assert sentence_texts(text) == ["First line", "second line.", "Third."]


def test_crlf_and_tabs_are_tolerated() -> None:
    text = "First sentence.\r\n\r\n\tSecond\tone."
    tokens = tokenize(text)
    assert len(tokens.paragraphs) == 2
    assert sentence_texts(text) == ["First sentence.", "Second\tone."]


def test_unicode_words_and_emoji() -> None:
    text = "Café 😀 done. naïve résumé."
    tokens = tokenize(text)
    assert [word.text for word in tokens.words] == [
        "Café",
        "done",
        "naïve",
        "résumé",
    ]
    assert len(tokens.sentences) == 2


def test_curly_quotes_and_em_dash() -> None:
    text = "“Really?” she asked — quietly. He nodded."
    assert sentence_texts(text) == ["“Really?” she asked — quietly.", "He nodded."]


def test_empty_and_whitespace_only_yield_nothing() -> None:
    for text in ("", "   ", "\r\n\t "):
        tokens = tokenize(text)
        assert tokens.sentences == ()
        assert tokens.words == ()
        assert tokens.paragraphs == ()


def test_one_word_and_no_punctuation() -> None:
    assert sentence_texts("Hello") == ["Hello"]
    assert tokenize("Hello").sentences[0].word_count == 1
    assert sentence_texts("one two three") == ["one two three"]


def test_all_caps_and_list_items() -> None:
    # A single newline does not start a new paragraph; only a blank line does.
    text = "ATTENTION\n\n- first item\n- second item"
    tokens = tokenize(text)
    assert len(tokens.paragraphs) == 2
    assert len(tokens.sentences) == 2


def test_feature_list_edge_case_text() -> None:
    """The TESTING_STRATEGY section 7 checklist in one pass must not crash."""
    text = (
        "Visit https://example.com or mail a@b.com.\n"
        "Prices: 15%, $50, 1,200 and 3.5.\n"
        "Dates: 12 March 2025 and 2025-03-12.\n"
        "\tTabbed line with “nested ‘quotes’” — and an em dash.\n"
        "ALL CAPS AND CamelCase terms like FastAPI.\n"
        "Ends with ellipsis…"
    )
    tokens = tokenize(text)
    assert tokens.sentences
    for word in tokens.words:
        assert text[word.start : word.end] == word.text
    for sentence in tokens.sentences:
        assert text[sentence.start : sentence.end] == sentence.text


def test_paragraph_spans_trim_whitespace() -> None:
    spans = split_paragraph_spans("  a  \n\n  b  ")
    assert spans == [(2, 3), (9, 10)]
