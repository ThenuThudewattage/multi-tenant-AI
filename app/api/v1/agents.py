"""Agent management endpoints."""

from typing import List
import json
import uuid

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Agent
from app.core.constants import TENANT_ID_HEADER
from app.schemas import AgentCreate, AgentResponse
from app.services.database import get_db
from app.services.tenant_service import TenantService

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])


def get_tenant_id(tenant_id: str = Header(..., alias=TENANT_ID_HEADER)) -> str:
    """Extract tenant ID from the request header."""
    if not tenant_id:
        raise HTTPException(status_code=400, detail="Tenant ID not found in context")
    return tenant_id


@router.post("", response_model=AgentResponse)
async def create_agent(
    agent: AgentCreate,
    session: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
):
    """Create a new agent."""
    # Verify tenant exists
    tenant = await TenantService.get_tenant(session, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")

    db_agent = Agent(
        id=str(uuid.uuid4()),
        tenant_id=tenant_id,
        name=agent.name,
        agent_type=agent.agent_type,
        config=json.dumps(agent.config or {}),
        is_active=True,
    )

    session.add(db_agent)
    await session.commit()
    await session.refresh(db_agent)

    payload = {
        "id": db_agent.id,
        "tenant_id": db_agent.tenant_id,
        "name": db_agent.name,
        "agent_type": db_agent.agent_type,
        "config": json.loads(db_agent.config) if db_agent.config else {},
        "is_active": db_agent.is_active,
        "created_at": db_agent.created_at,
        "updated_at": db_agent.updated_at,
    }
    return AgentResponse.model_validate(payload)


@router.get("", response_model=List[AgentResponse])
async def list_agents(
    session: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
):
    """List all agents for tenant."""
    query = select(Agent).where(
        (Agent.tenant_id == tenant_id) & (Agent.is_active == True)
    )
    result = await session.execute(query)
    agents = result.scalars().all()

    return [
        AgentResponse.model_validate(
            {
                "id": agent.id,
                "tenant_id": agent.tenant_id,
                "name": agent.name,
                "agent_type": agent.agent_type,
                "config": json.loads(agent.config) if agent.config else {},
                "is_active": agent.is_active,
                "created_at": agent.created_at,
                "updated_at": agent.updated_at,
            }
        )
        for agent in agents
    ]


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: str,
    session: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
):
    """Get agent details."""
    query = select(Agent).where(
        (Agent.id == agent_id) & (Agent.tenant_id == tenant_id)
    )
    result = await session.execute(query)
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    payload = {
        "id": agent.id,
        "tenant_id": agent.tenant_id,
        "name": agent.name,
        "agent_type": agent.agent_type,
        "config": json.loads(agent.config) if agent.config else {},
        "is_active": agent.is_active,
        "created_at": agent.created_at,
        "updated_at": agent.updated_at,
    }
    return AgentResponse.model_validate(payload)
