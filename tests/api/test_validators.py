"""Validator limits for submitted text (API_CONTRACT.md sections 1 and 2)."""

from __future__ import annotations

from fastapi import FastAPI

from app.config import settings


def test_valid_text_accepted(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().post(
        "/_test/text", json={"text": "The cat sat on the mat."}
    )

    assert response.status_code == 200
    assert response.json() == {"words": 6}


def test_empty_text_rejected(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().post("/_test/text", json={"text": ""})

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert error["details"]["fields"][0]["type"] == "empty_text"
    assert "text" in error["details"]["fields"][0]["location"]


def test_whitespace_only_text_rejected(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().post("/_test/text", json={"text": "  \n\t  "})

    assert response.status_code == 422
    assert response.json()["error"]["details"]["fields"][0]["type"] == "empty_text"


def test_null_byte_rejected(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().post(
        "/_test/text", json={"text": "Hello\x00 world."}
    )

    assert response.status_code == 422
    assert (
        response.json()["error"]["details"]["fields"][0]["type"]
        == "control_character"
    )


def test_other_control_character_rejected(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().post("/_test/text", json={"text": "Bell\x07here."})

    assert response.status_code == 422
    assert (
        response.json()["error"]["details"]["fields"][0]["type"]
        == "control_character"
    )


def test_tab_newline_and_carriage_return_allowed(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().post(
        "/_test/text", json={"text": "First line.\nSecond\tline.\r\nThird."}
    )

    assert response.status_code == 200


def test_missing_text_field_rejected(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().post("/_test/text", json={})

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert error["details"]["fields"][0]["location"] == "body.text"


def test_word_limit_enforced(app_with_probes: FastAPI, client_factory) -> None:
    text = " ".join(["word"] * (settings.max_words + 1))

    response = client_factory().post("/_test/text", json={"text": text})

    assert response.status_code == 413
    error = response.json()["error"]
    assert error["code"] == "TEXT_TOO_LONG"
    assert error["details"]["max_words"] == settings.max_words
    assert error["details"]["received_words"] == settings.max_words + 1


def test_character_limit_enforced(app_with_probes: FastAPI, client_factory) -> None:
    # Few words, many characters: only the character limit can trigger here.
    text = " ".join(["a" * 300] * 2_000)

    response = client_factory().post("/_test/text", json={"text": text})

    assert response.status_code == 413
    error = response.json()["error"]
    assert error["code"] == "TEXT_TOO_LONG"
    assert error["details"]["max_chars"] == settings.max_chars
    assert error["details"]["received_chars"] == len(text)


def test_limit_failure_does_not_echo_the_text(
    app_with_probes: FastAPI, client_factory
) -> None:
    text = "MARKERWORD " + " ".join(["word"] * settings.max_words)

    response = client_factory().post("/_test/text", json={"text": text})

    assert response.status_code == 413
    assert "MARKERWORD" not in response.text
