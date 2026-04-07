"""Multi-tenancy service."""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Tenant


class TenantService:
    """Service for managing multi-tenant operations with RLS mock."""

    @staticmethod
    async def get_tenant(
        session: AsyncSession, tenant_id: str
    ) -> Optional[Tenant]:
        """Get tenant by ID with RLS simulation."""
        # Mock Row-Level Security: verify tenant exists and is active
        query = select(Tenant).where(
            (Tenant.id == tenant_id) & (Tenant.is_active == True)
        )
        result = await session.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_tenant_by_slug(
        session: AsyncSession, slug: str
    ) -> Optional[Tenant]:
        """Get tenant by slug."""
        query = select(Tenant).where(Tenant.slug == slug)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def create_tenant(
        session: AsyncSession, tenant_id: str, name: str, slug: str
    ) -> Tenant:
        """Create new tenant."""
        tenant = Tenant(id=tenant_id, name=name, slug=slug, is_active=True)
        session.add(tenant)
        await session.commit()
        await session.refresh(tenant)
        return tenant

    @staticmethod
    async def list_tenants(session: AsyncSession) -> list[Tenant]:
        """List all active tenants."""
        query = select(Tenant).where(Tenant.is_active == True)
        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def deactivate_tenant(
        session: AsyncSession, tenant_id: str
    ) -> Optional[Tenant]:
        """Deactivate tenant (soft delete with RLS)."""
        tenant = await TenantService.get_tenant(session, tenant_id)
        if tenant:
            tenant.is_active = False
            await session.commit()
            await session.refresh(tenant)
        return tenant

    @staticmethod
    def apply_tenant_filter(query, model_class, tenant_id: str):
        """
        Apply tenant filtering to a query (RLS mock).
        This ensures queries are scoped to specific tenants.
        """
        # Assumes model has a tenant_id field
        if hasattr(model_class, "tenant_id"):
            return query.where(model_class.tenant_id == tenant_id)
        return query
