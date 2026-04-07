"""Multi-tenant middleware for extracting X-Tenant-ID header."""

from typing import Callable

from fastapi import HTTPException, Request
from starlette.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.constants import TENANT_ID_HEADER


class TenantMiddleware(BaseHTTPMiddleware):
    """
    Middleware to extract and validate X-Tenant-ID header.
    Implements multi-tenancy support by scoping requests to tenants.
    """

    async def dispatch(self, request: Request, call_next: Callable) -> any:
        """Process request and add tenant context."""
        # Skip middleware for health check endpoints
        if request.url.path in {
            "/api/v1/health",
            "/api/v1/health/detailed",
            "/docs",
            "/redoc",
            "/openapi.json",
        }:
            return await call_next(request)

        # Extract tenant ID from header
        tenant_id = request.headers.get(TENANT_ID_HEADER)

        if not tenant_id:
            return JSONResponse(
                status_code=400,
                content={"detail": f"Missing required header: {TENANT_ID_HEADER}"},
            )

        # Store tenant_id in request state for use in dependencies
        request.state.tenant_id = tenant_id

        # Process request
        response = await call_next(request)
        return response
