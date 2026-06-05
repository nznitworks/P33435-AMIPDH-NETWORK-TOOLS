"""Tests for liveness and readiness endpoints."""

from fastapi.testclient import TestClient


def test_live_endpoint(client: TestClient) -> None:
    """Liveness endpoint should return UP."""
    response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "UP"}


def test_ready_endpoint(client: TestClient) -> None:
    """Readiness endpoint should return UP."""
    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "UP"}
