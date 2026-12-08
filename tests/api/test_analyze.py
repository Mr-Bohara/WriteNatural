"""API tests for POST /api/v1/analyze (API_CONTRACT.md section 3.2)."""

from __future__ import annotations

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from app.core.offsets import code_point_to_utf16, utf16_to_code_point

ANALYZE_URL = "/api/v1/analyze"


def post_analyze(client: TestClient, text: str, **kwargs: object):
    return client.post(ANALYZE_URL, json={"text": text}, **kwargs)  # type: ignore[arg-type]


def test_response_has_the_exact_contract_shape(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    response = post_analyze(client, "The the cat sat on the mat. It was very very nice.")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {
        "statistics",
        "readability",
        "findings",
        "skipped_rules",
        "processing_ms",
    }
    assert set(body["statistics"]) == {
        "characters",
        "words",
        "sentences",
        "paragraphs",
        "avg_words_per_sentence",
    }
    assert set(body["readability"]) == {
        "flesch_reading_ease",
        "flesch_kincaid_grade",
        "method_note",
    }
    assert body["skipped_rules"] == []
    assert isinstance(body["processing_ms"], int)
    assert body["processing_ms"] >= 0


def test_statistics_are_correct(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    body = post_analyze(client, "The the cat sat on the mat. It was very very nice.").json()

    assert body["statistics"]["words"] == 12
    assert body["statistics"]["sentences"] == 2
    assert body["statistics"]["paragraphs"] == 1
    assert body["statistics"]["avg_words_per_sentence"] == 6.0


def test_findings_carry_rule_ids_and_consistent_offsets(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    text = "The the cat sat on the mat. It was very very nice."
    body = post_analyze(client, text).json()

    assert body["findings"]
    for finding in body["findings"]:
        assert set(finding) == {
            "id",
            "rule_id",
            "category",
            "severity",
            "start",
            "end",
            "snippet",
            "message",
            "suggestion",
        }
        assert text[finding["start"] : finding["end"]] == finding["snippet"]

    first = body["findings"][0]
    assert first["id"] == "f_001"
    assert first["rule_id"] == "repetition.adjacent_word"
    assert first["category"] == "repetition"
    assert first["severity"] == "warning"


def test_emoji_offsets_use_code_points_and_match_the_frontend_conversion(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    text = "Café 😀 the the cat."
    body = post_analyze(client, text).json()

    repeated = [
        finding
        for finding in body["findings"]
        if finding["rule_id"] == "repetition.adjacent_word"
    ]
    assert len(repeated) == 1
    finding = repeated[0]

    assert (finding["start"], finding["end"]) == (7, 14)
    assert text[finding["start"] : finding["end"]] == "the the"
    # The same conversion the frontend will use (DEC-021).
    utf16_start = code_point_to_utf16(text, finding["start"])
    utf16_end = code_point_to_utf16(text, finding["end"])
    assert utf16_start == 8
    assert utf16_end == 15
    assert utf16_to_code_point(text, utf16_start) == finding["start"]
    assert utf16_to_code_point(text, utf16_end) == finding["end"]


def test_accented_text_keeps_offsets_aligned(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    text = "naïve résumé café. naïve."
    body = post_analyze(client, text).json()

    for finding in body["findings"]:
        assert text[finding["start"] : finding["end"]] == finding["snippet"]


def test_clean_text_has_no_findings_or_skipped_rules(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    body = post_analyze(client, "The cat sat on a warm mat.").json()

    assert body["findings"] == []
    assert body["skipped_rules"] == []


def test_empty_text_returns_422(client_factory: Callable[..., TestClient]) -> None:
    response = post_analyze(client_factory(), "")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_whitespace_only_text_returns_422(
    client_factory: Callable[..., TestClient],
) -> None:
    assert post_analyze(client_factory(), "   \r\n\t").status_code == 422


def test_non_english_language_is_rejected(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    response = client.post(
        ANALYZE_URL, json={"text": "Some text.", "options": {"language": "fr"}}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_malformed_json_returns_400(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    response = client.post(
        ANALYZE_URL,
        content="{not json",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_REQUEST"


def test_missing_text_returns_422(client_factory: Callable[..., TestClient]) -> None:
    response = client_factory().post(ANALYZE_URL, json={})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_oversized_content_length_is_rejected_before_parsing(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    response = client.post(
        ANALYZE_URL,
        content='{"text": "hello"}',
        headers={
            "Content-Type": "application/json",
            "Content-Length": "999999999",
        },
    )

    assert response.status_code == 413
    body = response.json()
    assert body["error"]["code"] == "TEXT_TOO_LONG"
    assert body["error"]["details"]["max_body_bytes"] == 4_000_000


@pytest.mark.parametrize(
    "text",
    [
        "Hello",
        "one two three",
        "ATTENTION PLEASE",
        "Line one.\r\n\r\nLine two.",
        "\tTabbed line.",
        "Visit https://example.com or mail a@b.com.",
        "Use e.g. this, i.e. that, in the U.S. now. Then stop.",
        "The value is 3.5. It costs $50.",
        "Wait... maybe not. Then it happened!",
    ],
)
def test_edge_case_texts_are_analyzed_without_crashing(
    client_factory: Callable[..., TestClient], text: str
) -> None:
    response = post_analyze(client_factory(), text)

    assert response.status_code == 200
    body = response.json()
    assert body["statistics"]["words"] >= 1
    for finding in body["findings"]:
        assert text[finding["start"] : finding["end"]] == finding["snippet"]
