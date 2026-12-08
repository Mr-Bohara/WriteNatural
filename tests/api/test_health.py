"""Tests for GET /api/v1/health (API_CONTRACT.md section 3.1)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

# The Host policy accepts loopback names only (SECURITY_PRIVACY.md section 4.1),
# so the test client must present a loopback Host rather than "testserver".
client = TestClient(app, base_url="http://127.0.0.1:8000")


def test_health_returns_documented_shape() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"status", "version", "database"}
    assert body["status"] == "ok"
    assert body["database"] in {"ok", "unavailable"}


def test_health_reports_version() -> None:
    body = client.get("/api/v1/health").json()

    assert body["version"] == "0.1.0"
