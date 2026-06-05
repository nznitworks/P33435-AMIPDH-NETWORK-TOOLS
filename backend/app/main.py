"""Application entrypoint for the Network Health Checker backend."""

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings


def create_application() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Backend API for probing HTTP, DNS, and TCP network reachability.",
    )
    application.include_router(api_router, prefix=settings.api_prefix)
    return application


app = create_application()
