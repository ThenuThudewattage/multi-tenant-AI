"""API v1 routes."""

from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.workflows import router as workflows_router
from app.api.v1.agents import router as agents_router

api_router = APIRouter()

# Include routers
api_router.include_router(health_router)
api_router.include_router(workflows_router)
api_router.include_router(agents_router)

__all__ = ["api_router"]
