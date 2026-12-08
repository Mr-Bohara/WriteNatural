"""API tests for POST /api/v1/compare (API_CONTRACT.md section 3.5)."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

COMPARE_URL = "/api/v1/compare"


def post_compare(client: TestClient, original: str, revised: str):
    return client.post(COMPARE_URL, json={"original": original, "revised": revised})


def rebuild(ops: list[dict], side: set[str]) -> str:
    return "".join(op["text"] for op in ops if op["op"] in side)


def test_compare_response_has_the_contract_shape(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_compare(
        client_factory(), "We went in order to win.", "We went to win."
    )

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"diff", "meaning_checks"}
    assert set(body["meaning_checks"]) == {
        "numbers_preserved",
        "protected_terms_preserved",
        "negations_preserved",
        "warnings",
    }
    for op in body["diff"]:
        assert set(op) == {"op", "text"}
        assert op["op"] in {"equal", "insert", "delete"}


def test_diff_reconstructs_both_texts(
    client_factory: Callable[..., TestClient],
) -> None:
    original = "Café 😀 owners met in order to plan the day on 12 March 2025."
    revised = "Café 😀 owners met to plan the day on 12 March 2025."
    ops = post_compare(client_factory(), original, revised).json()["diff"]

    assert rebuild(ops, {"equal", "delete"}) == original
    assert rebuild(ops, {"equal", "insert"}) == revised


def test_conservative_rewrite_keeps_every_meaning_check_true(
    client_factory: Callable[..., TestClient],
) -> None:
    checks = post_compare(
        client_factory(),
        "The team met early in order to review the draft.",
        "The team met early to review the draft.",
    ).json()["meaning_checks"]

    assert checks == {
        "numbers_preserved": True,
        "protected_terms_preserved": True,
        "negations_preserved": True,
        "warnings": [],
    }


def test_changed_number_is_reported(
    client_factory: Callable[..., TestClient],
) -> None:
    checks = post_compare(
        client_factory(), "We sold 42 units.", "We sold 43 units."
    ).json()["meaning_checks"]

    assert checks["numbers_preserved"] is False
    assert checks["warnings"]


def test_removed_negation_is_reported(
    client_factory: Callable[..., TestClient],
) -> None:
    checks = post_compare(
        client_factory(), "This is not safe.", "This is safe."
    ).json()["meaning_checks"]

    assert checks["negations_preserved"] is False


def test_lost_protected_term_is_reported(
    client_factory: Callable[..., TestClient],
) -> None:
    checks = post_compare(
        client_factory(),
        "The FastAPI service ran on 12 March 2025.",
        "The service ran that day.",
    ).json()["meaning_checks"]

    assert checks["protected_terms_preserved"] is False


def test_an_empty_revised_text_is_allowed(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_compare(client_factory(), "One sentence.", "")

    assert response.status_code == 200
    body = response.json()
    assert rebuild(body["diff"], {"equal", "insert"}) == ""
    assert rebuild(body["diff"], {"equal", "delete"}) == "One sentence."


def test_empty_original_is_a_validation_error(
    client_factory: Callable[..., TestClient],
) -> None:
    response = post_compare(client_factory(), "   ", "Anything.")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_identical_texts_produce_a_single_equal_op(
    client_factory: Callable[..., TestClient],
) -> None:
    text = "The team met early."
    body = post_compare(client_factory(), text, text).json()

    assert body["diff"] == [{"op": "equal", "text": text}]
    assert body["meaning_checks"]["warnings"] == []
