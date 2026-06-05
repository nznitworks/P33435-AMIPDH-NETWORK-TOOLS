"""Top-level API router."""

from fastapi import APIRouter

from app.api.routes.health import router as health_router
from app.api.routes.network_checks import router as network_checks_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(network_checks_router, prefix="/checks", tags=["checks"])
