"""Tests for network check endpoints."""

from fastapi.testclient import TestClient


def test_dns_validation_error_for_invalid_record_type(client: TestClient) -> None:
    """DNS endpoint should reject unsupported record types."""
    response = client.post(
        "/api/v1/checks/dns",
        json={"hostname": "example.com", "record_type": "TXT"},
    )

    assert response.status_code == 422


def test_tcp_validation_error_for_invalid_port(client: TestClient) -> None:
    """TCP endpoint should reject invalid port numbers."""
    response = client.post(
        "/api/v1/checks/tcp",
        json={"host": "localhost", "port": 70000, "timeout_seconds": 1},
    )

    assert response.status_code == 422


def test_http_check_handles_unreachable_host(client: TestClient) -> None:
    """HTTP endpoint should return handled failure payload for unreachable hosts."""
    response = client.post(
        "/api/v1/checks/http",
        json={"url": "http://127.0.0.1:1", "timeout_seconds": 0.5, "expected_status": 200},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert "failed" in body["detail"].lower()


def test_egress_check_returns_summary(client: TestClient) -> None:
    """Egress endpoint should return aggregate status for provided URLs."""
    response = client.post(
        "/api/v1/checks/egress",
        json={
            "urls": [
                "http://127.0.0.1:1",
                "http://127.0.0.1:2",
            ],
            "timeout_seconds": 0.5,
            "expected_status": 200,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["failure_count"] == 2
    assert len(body["results"]) == 2
