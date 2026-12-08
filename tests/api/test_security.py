"""Loopback-only request policy (SECURITY_PRIVACY.md sections 4.1-4.2, T2)."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware import CONTENT_SECURITY_POLICY


def test_health_reachable_from_loopback(client_factory) -> None:
    assert client_factory().get("/api/v1/health").status_code == 200


def test_localhost_host_allowed(app: FastAPI) -> None:
    client = TestClient(app, base_url="http://localhost:8000")

    assert client.get("/api/v1/health").status_code == 200


def test_foreign_host_rejected(app: FastAPI) -> None:
    client = TestClient(app, base_url="http://evil.example.com")

    response = client.get("/api/v1/health")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_foreign_origin_rejected_on_state_changing_request(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().post(
        "/_test/text",
        json={"text": "Hello there."},
        headers={"Origin": "http://evil.example.com"},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_loopback_origin_accepted(
    app_with_probes: FastAPI, client_factory
) -> None:
    response = client_factory().post(
        "/_test/text",
        json={"text": "Hello there."},
        headers={"Origin": "http://127.0.0.1:8000"},
    )

    assert response.status_code == 200
    assert response.json() == {"words": 2}


def test_absent_origin_accepted(app_with_probes: FastAPI, client_factory) -> None:
    """Non-browser clients (curl, tests) send no Origin and are allowed."""
    response = client_factory().post("/_test/text", json={"text": "Hello there."})

    assert response.status_code == 200


def test_origin_check_does_not_block_reads(
    app_with_probes: FastAPI, client_factory
) -> None:
    """The Origin requirement covers state-changing requests only (section 3.10)."""
    response = client_factory().get(
        "/api/v1/health", headers={"Origin": "http://evil.example.com"}
    )

    assert response.status_code == 200


def test_non_json_body_rejected(app_with_probes: FastAPI, client_factory) -> None:
    response = client_factory().post(
        "/_test/text",
        content="text=Hello",
        headers={"Content-Type": "text/plain"},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_multipart_import_path_is_exempt(
    app_with_probes: FastAPI, client_factory
) -> None:
    """DEC-025: the import endpoint may receive multipart, so it must pass the
    content-type check and reach the router (which has no import route yet)."""
    response = client_factory().post(
        "/api/v1/documents/import",
        files={"file": ("sample.txt", b"hello", "text/plain")},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_csp_header_on_success(client_factory) -> None:
    response = client_factory().get("/api/v1/health")

    assert response.headers["content-security-policy"] == CONTENT_SECURITY_POLICY


def test_csp_header_on_rejection(app: FastAPI) -> None:
    client = TestClient(app, base_url="http://evil.example.com")

    response = client.get("/api/v1/health")

    assert response.status_code == 403
    assert response.headers["content-security-policy"] == CONTENT_SECURITY_POLICY
