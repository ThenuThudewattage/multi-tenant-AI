"""Database connection and session management."""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)

from app.core.config import settings

engine = create_async_engine(
    settings.database_url,
    echo=settings.database_echo,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False, future=True
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency injection for database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database tables."""
    from app.models import Base
    from sqlalchemy import select
    from app.models import Tenant, Agent
    import json

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Seed default records for a usable first-run experience.
    async with AsyncSessionLocal() as session:
        tenant = await session.get(Tenant, "default-tenant")
        if tenant is None:
            session.add(
                Tenant(
                    id="default-tenant",
                    name="Default Tenant",
                    slug="default-tenant",
                    is_active=True,
                )
            )

        existing_agents = await session.execute(
            select(Agent.id).where(Agent.tenant_id == "default-tenant")
        )
        existing_ids = set(existing_agents.scalars().all())

        if "researcher-agent" not in existing_ids:
            session.add(
                Agent(
                    id="researcher-agent",
                    tenant_id="default-tenant",
                    name="Research Agent",
                    agent_type="researcher",
                    config=json.dumps({"temperature": 0.7, "max_tokens": 2000}),
                    is_active=True,
                )
            )

        if "reviewer-agent" not in existing_ids:
            session.add(
                Agent(
                    id="reviewer-agent",
                    tenant_id="default-tenant",
                    name="Review Agent",
                    agent_type="reviewer",
                    config=json.dumps({"temperature": 0.3, "max_tokens": 1000}),
                    is_active=True,
                )
            )

        await session.commit()


async def close_db() -> None:
    """Close database connections."""
    await engine.dispose()
