"""Sample tests demonstrating testing patterns."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.main import app
from app.services.database import get_db
from app.models import Base, Tenant, Workflow
from app.core.config import settings


# Test database setup
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def test_db():
    """Create in-memory test database."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with TestSessionLocal() as session:
        yield session
    
    await engine.dispose()


@pytest.fixture
async def client(test_db):
    """Create test client."""
    async def override_get_db():
        yield test_db
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def test_tenant(test_db):
    """Create test tenant."""
    tenant = Tenant(
        id="test-tenant",
        name="Test Tenant",
        slug="test-tenant",
        is_active=True,
    )
    test_db.add(tenant)
    await test_db.commit()
    return tenant


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_workflow_missing_tenant(client):
    """Test creating workflow without tenant ID header."""
    response = await client.post(
        "/api/v1/workflows",
        json={
            "name": "Test Workflow",
            "description": "Test"
        }
    )
    assert response.status_code == 400
    assert "X-Tenant-ID" in response.json()["detail"]


@pytest.mark.asyncio
async def test_create_workflow(client, test_tenant, test_db):
    """Test creating workflow with valid tenant."""
    response = await client.post(
        "/api/v1/workflows",
        json={
            "name": "Test Workflow",
            "description": "Test workflow"
        },
        headers={"X-Tenant-ID": "test-tenant"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Workflow"
    assert data["tenant_id"] == "test-tenant"
    assert data["state"] == "pending"


@pytest.mark.asyncio
async def test_list_agents(client):
    """Test listing agents for tenant."""
    response = await client.get(
        "/api/v1/agents",
        headers={"X-Tenant-ID": "test-tenant"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
