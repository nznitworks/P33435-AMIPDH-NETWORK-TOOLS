"""Schema models for health endpoints."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Simple service health payload."""

    status: str
