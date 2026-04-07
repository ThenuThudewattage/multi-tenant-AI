"""FastAPI application factory and setup."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from app.api.v1 import api_router
from app.core.config import settings
from app.middleware.tenant_middleware import TenantMiddleware
from app.services.database import init_db, close_db
from app.services.redis_service import RedisService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan - startup and shutdown."""
    # Startup
    print(f"Starting {settings.app_name} v{settings.app_version}...")
    await init_db()
    await RedisService.initialize()
    print("✓ Database initialized")
    print("✓ Redis connected")
    
    yield
    
    # Shutdown
    print("Shutting down...")
    await close_db()
    await RedisService.close()
    print("✓ Connections closed")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Production-grade multi-tenant agentic AI orchestrator",
        lifespan=lifespan,
    )

    # Add middleware
    app.add_middleware(TenantMiddleware)

    # Add routes
    app.include_router(api_router)

    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        if isinstance(exc, HTTPException):
            return JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.detail},
            )
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "error_code": "INTERNAL_ERROR",
            },
        )

    return app


app = create_app()
