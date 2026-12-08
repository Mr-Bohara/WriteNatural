"""Every error code in API_CONTRACT.md section 2 is producible and shaped alike."""

from __future__ import annotations

from fastapi import FastAPI


def _error(response) -> dict:
    body = response.json()
    assert set(body) == {"error"}, "the response must carry exactly one 'error' key"
    assert set(body["error"]) == {"code", "message", "details"}
    assert isinstance(body["error"]["message"], str) and body["error"]["message"]
    assert isinstance(body["error"]["details"], dict)
    return body["error"]


def test_unknown_path_returns_404_not_found(client_factory) -> None:
    response = client_factory().get("/api/v1/does-not-exist")

    assert response.status_code == 404
    assert _error(response)["code"] == "NOT_FOUND"


def test_invalid_request_returns_400(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().get("/_test/invalid-request")

    assert response.status_code == 400
    assert _error(response)["code"] == "INVALID_REQUEST"


def test_malformed_json_returns_400(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().post(
        "/_test/text",
        content='{"text": ',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    assert _error(response)["code"] == "INVALID_REQUEST"


def test_forbidden_returns_403(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().get("/_test/forbidden")

    assert response.status_code == 403
    assert _error(response)["code"] == "FORBIDDEN"


def test_conflict_returns_409(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().get("/_test/conflict")

    assert response.status_code == 409
    assert _error(response)["code"] == "CONFLICT"


def test_text_too_long_returns_413(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().get("/_test/too-long")

    assert response.status_code == 413
    error = _error(response)
    assert error["code"] == "TEXT_TOO_LONG"
    assert error["details"] == {"max_words": 50_000, "received_words": 60_000}


def test_validation_failed_returns_422(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().get("/_test/validation-failed")

    assert response.status_code == 422
    assert _error(response)["code"] == "VALIDATION_ERROR"


def test_database_unavailable_returns_503(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().get("/_test/unavailable")

    assert response.status_code == 503
    assert _error(response)["code"] == "DATABASE_UNAVAILABLE"


def test_timeout_returns_504(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().get("/_test/timeout")

    assert response.status_code == 504
    assert _error(response)["code"] == "TIMEOUT"


def test_unexpected_error_returns_500_without_user_text(
    app_with_probes: FastAPI, client_factory
) -> None:
    client = client_factory(raise_server_exceptions=False)
    response = client.get("/_test/unexpected")

    assert response.status_code == 500
    error = _error(response)
    assert error["code"] == "INTERNAL_ERROR"
    assert "ZZ-MARKER-IN-EXCEPTION-MESSAGE" not in response.text
    assert error["details"] == {}


def test_error_shape_is_identical_across_codes(
    app_with_probes: FastAPI, client_factory
) -> None:
    client = client_factory(raise_server_exceptions=False)
    paths = [
        "/_test/invalid-request",
        "/_test/forbidden",
        "/_test/not-found",
        "/_test/conflict",
        "/_test/too-long",
        "/_test/validation-failed",
        "/_test/unavailable",
        "/_test/timeout",
        "/_test/unexpected",
    ]

    codes = set()
    for path in paths:
        response = client.get(path)
        codes.add((response.status_code, _error(response)["code"]))

    assert codes == {
        (400, "INVALID_REQUEST"),
        (403, "FORBIDDEN"),
        (404, "NOT_FOUND"),
        (409, "CONFLICT"),
        (413, "TEXT_TOO_LONG"),
        (422, "VALIDATION_ERROR"),
        (503, "DATABASE_UNAVAILABLE"),
        (504, "TIMEOUT"),
        (500, "INTERNAL_ERROR"),
    }
