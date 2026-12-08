"""API tests for POST /api/v1/rewrite and /api/v1/rewrite/apply."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

REWRITE_URL = "/api/v1/rewrite"
APPLY_URL = "/api/v1/rewrite/apply"

SIMPLE_TEXT = "The team met early in order to review the draft."
LONG_TEXT = (
    "The research team collected water samples from the river every morning "
    "before sunrise; the lab then measured the temperature and the oxygen level "
    "of each sample and recorded the results in a shared spreadsheet."
)


def post_rewrite(
    client: TestClient, text: str, options: dict | None = None
):
    return client.post(REWRITE_URL, json={"text": text, "options": options or {}})


def test_rewrite_response_has_the_contract_shape(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_rewrite(client_factory(), SIMPLE_TEXT)

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {
        "suggestions",
        "unchanged_sentences",
        "protected_spans",
        "dropped_suggestions",
        "processing_ms",
    }
    assert isinstance(body["processing_ms"], int)
    suggestion = body["suggestions"][0]
    assert set(suggestion) == {
        "id",
        "rule_id",
        "start",
        "end",
        "original",
        "replacement",
        "explanation",
        "confidence",
        "meaning_risk",
        "warnings",
    }
    assert suggestion["id"] == "s_001"
    assert suggestion["rule_id"] == "rewrite.wordy_phrase"
    assert suggestion["confidence"] == "high"
    assert suggestion["meaning_risk"] is False
    assert suggestion["warnings"] == []
    assert SIMPLE_TEXT[suggestion["start"] : suggestion["end"]] == "in order to"


def test_suggestions_never_overlap_and_slice_the_text(
    client_factory: Callable[..., TestClient],
) -> None:
    body = post_rewrite(
        client_factory(),
        "Prior to the vote, the team met in order to review the plan with regard "
        "to the budget.",
    ).json()
    spans = sorted(
        (suggestion["start"], suggestion["end"]) for suggestion in body["suggestions"]
    )

    assert len(spans) == 3
    for before, after in zip(spans, spans[1:]):
        assert before[1] <= after[0]


def test_protected_sentence_is_left_unchanged(
    client_factory: Callable[..., TestClient],
) -> None:
    body = post_rewrite(
        client_factory(),
        "The report cost $50 in order to print it, and the team paid later.",
    ).json()

    assert body["suggestions"] == []
    assert len(body["unchanged_sentences"]) == 1
    assert "number" in body["unchanged_sentences"][0]["reason"]
    assert body["dropped_suggestions"] == [
        {"rule_id": "rewrite.wordy_phrase", "reason": "protected"}
    ]
    assert body["protected_spans"][0]["kind"] == "number"


def test_user_protected_terms_from_options_are_honoured(
    client_factory: Callable[..., TestClient],
) -> None:
    body = post_rewrite(
        client_factory(),
        "Maria Gonzalez wrote the summary in order to help the team.",
        {"protected_terms": ["Maria Gonzalez"]},
    ).json()

    assert body["suggestions"] == []
    assert body["protected_spans"]
    assert any(span["kind"] == "term" for span in body["protected_spans"])


def test_light_strength_does_not_split_but_moderate_does(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()

    light = post_rewrite(client, LONG_TEXT, {"strength": "light"}).json()
    moderate = post_rewrite(client, LONG_TEXT, {"strength": "moderate"}).json()

    assert light["suggestions"] == []
    assert [s["rule_id"] for s in moderate["suggestions"]] == [
        "rewrite.split_sentence"
    ]


def test_pronoun_risk_warning_is_visible_through_the_api(
    client_factory: Callable[..., TestClient],
) -> None:
    text = (
        "The site was checked twice before the launch because the team wanted to "
        "be careful, and it was cleared for use by the safety team after the "
        "final inspection on Friday."
    )
    body = post_rewrite(client_factory(), text, {"strength": "moderate"}).json()

    suggestion = body["suggestions"][0]
    assert suggestion["meaning_risk"] is True
    assert [warning["code"] for warning in suggestion["warnings"]] == [
        "pronoun_reference_risk"
    ]
    assert suggestion["warnings"][0]["message"].endswith("Check the meaning.")


def test_unknown_option_field_is_ignored(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_rewrite(
        client_factory(), SIMPLE_TEXT, {"strength": "light", "tone": "neutral"}
    )

    assert response.status_code == 200


def test_invalid_strength_is_a_validation_error(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_rewrite(client_factory(), SIMPLE_TEXT, {"strength": "extreme"})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_empty_text_is_a_validation_error(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_rewrite(client_factory(), "   ")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_empty_protected_term_is_a_validation_error(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_rewrite(client_factory(), SIMPLE_TEXT, {"protected_terms": ["  "]})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_too_many_protected_terms_is_a_validation_error(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_rewrite(
        client_factory(),
        SIMPLE_TEXT,
        {"protected_terms": [f"term{index}" for index in range(201)]},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_apply_with_zero_accepted_suggestions_is_identical(
    client_factory: Callable[..., TestClient],
) -> None:
    text = "Line one.\r\nLine two in order to test.\r\n"
    response = client_factory().post(
        APPLY_URL, json={"text": text, "suggestions": [], "accepted_ids": []}
    )

    assert response.status_code == 200
    assert response.json() == {"text": text, "applied": [], "skipped": []}


def test_apply_uses_the_returned_suggestions(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    text = "We met early in order to review the draft."
    rewrite = post_rewrite(client, text).json()
    suggestion = rewrite["suggestions"][0]

    response = client.post(
        APPLY_URL,
        json={
            "text": text,
            "suggestions": [
                {
                    "id": suggestion["id"],
                    "start": suggestion["start"],
                    "end": suggestion["end"],
                    "replacement": suggestion["replacement"],
                    "original": suggestion["original"],
                }
            ],
            "accepted_ids": [suggestion["id"]],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["text"] == "We met early to review the draft."
    assert body["applied"] == ["s_001"]
    assert body["skipped"] == []


def test_apply_skips_a_stale_suggestion(
    client_factory: Callable[..., TestClient],
) -> None:
    client = client_factory()
    text = "We met early in order to review the draft."
    suggestion = post_rewrite(client, text).json()["suggestions"][0]
    changed = text.replace("in order to", "so that")

    body = client.post(
        APPLY_URL,
        json={
            "text": changed,
            "suggestions": [
                {
                    "id": suggestion["id"],
                    "start": suggestion["start"],
                    "end": suggestion["end"],
                    "replacement": suggestion["replacement"],
                    "original": suggestion["original"],
                }
            ],
            "accepted_ids": [suggestion["id"]],
        },
    ).json()

    assert body["text"] == changed
    assert body["applied"] == []
    assert body["skipped"] == ["s_001"]


def test_apply_skips_an_unknown_id(
    client_factory: Callable[..., TestClient],
) -> None:
    text = "We met early."
    body = client_factory().post(
        APPLY_URL, json={"text": text, "suggestions": [], "accepted_ids": ["s_999"]}
    ).json()

    assert body == {"text": text, "applied": [], "skipped": ["s_999"]}


def test_apply_rejects_empty_text(
    client_factory: Callable[..., TestClient],
) -> None:
    response = client_factory().post(
        APPLY_URL, json={"text": "", "suggestions": [], "accepted_ids": []}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
