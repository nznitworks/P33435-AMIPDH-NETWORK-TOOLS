"""Shared pytest fixtures for API tests."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client() -> TestClient:
    """Create a synchronous test client for FastAPI routes."""
    return TestClient(app)
