"""Tenant schema."""

from pydantic import BaseModel, Field


class TenantContext(BaseModel):
    """Tenant context for request scope."""

    tenant_id: str = Field(..., description="Unique tenant identifier")
