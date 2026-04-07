"""Health check and diagnostics endpoints."""

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.database import get_db
from app.services.redis_service import RedisService

router = APIRouter(prefix="/api/v1", tags=["health"])


@router.get("/health")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "0.1.0",
    }


@router.get("/health/detailed")
async def detailed_health_check(session: AsyncSession = Depends(get_db)):
    """Detailed health check with database and Redis status."""
    db_status = "connected"
    redis_status = "connected"

    try:
        # Test database connection
        await session.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"error: {str(e)}"

    try:
        # Test Redis connection
        if RedisService._instance:
            await RedisService.get("health_check_test")
    except Exception as e:
        redis_status = f"error: {str(e)}"

    return {
        "status": "healthy" if db_status == "connected" and redis_status == "connected" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "redis": redis_status,
        "version": "0.1.0",
    }
