"""Sample data and initialization script."""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.core.config import settings
from app.models import Base, Tenant, Workflow, Agent
from app.services.database import init_db


async def seed_data():
    """Seed database with sample data."""
    engine = create_async_engine(settings.database_url)
    
    # Initialize DB
    await init_db()
    
    # Create session
    AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as session:
        # Create additional tenants
        tenants = [
            Tenant(
                id=str(uuid.uuid4()),
                name="Acme Corporation",
                slug="acme-corp",
                is_active=True,
            ),
            Tenant(
                id=str(uuid.uuid4()),
                name="Tech Innovations Inc",
                slug="tech-innovations",
                is_active=True,
            ),
        ]
        
        for tenant in tenants:
            session.add(tenant)
        
        await session.commit()
        
        # Create sample workflows
        for tenant in tenants:
            workflows = [
                Workflow(
                    id=str(uuid.uuid4()),
                    tenant_id=tenant.id,
                    name="Market Analysis",
                    description="Analyze competitive landscape",
                    state="pending",
                    data="{}",
                ),
                Workflow(
                    id=str(uuid.uuid4()),
                    tenant_id=tenant.id,
                    name="Trend Research",
                    description="Research industry trends",
                    state="pending",
                    data="{}",
                ),
            ]
            
            for workflow in workflows:
                session.add(workflow)
        
        await session.commit()
        
        print("✓ Sample data seeded successfully")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_data())
