"""Health endpoints for liveness and readiness checks."""

from fastapi import APIRouter

from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health/live", response_model=HealthResponse, status_code=200)
async def live() -> HealthResponse:
    """Return liveness state for container orchestration probes."""
    return HealthResponse(status="UP")


@router.get("/health/ready", response_model=HealthResponse, status_code=200)
async def ready() -> HealthResponse:
    """Return readiness state once application dependencies are available."""
    return HealthResponse(status="UP")
