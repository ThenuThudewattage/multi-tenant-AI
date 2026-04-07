"""Workflow API endpoints."""

from typing import Optional
import uuid
import json

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.workflow import WorkflowBuilder
from app.core.constants import TENANT_ID_HEADER
from app.models import Workflow, WorkflowExecution
from app.schemas import (
    WorkflowCreate,
    WorkflowResponse,
    WorkflowExecutionInput,
    WorkflowExecutionResponse,
    ResearchInput,
)
from app.services.database import get_db
from app.services.tenant_service import TenantService

router = APIRouter(prefix="/api/v1/workflows", tags=["workflows"])


def get_tenant_id(request: Request) -> str:
    """Extract tenant ID from request context."""
    tenant_id = getattr(request.state, "tenant_id", None)
    if not tenant_id:
        raise HTTPException(status_code=400, detail="Tenant ID not found in context")
    return tenant_id


@router.post("", response_model=WorkflowResponse)
async def create_workflow(
    workflow: WorkflowCreate,
    session: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
):
    """Create a new workflow."""
    # Verify tenant exists
    tenant = await TenantService.get_tenant(session, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")

    # Create workflow
    db_workflow = Workflow(
        id=str(uuid.uuid4()),
        tenant_id=tenant_id,
        name=workflow.name,
        description=workflow.description,
        state="pending",
        data="{}",
    )

    session.add(db_workflow)
    await session.commit()
    await session.refresh(db_workflow)

    return WorkflowResponse.model_validate(db_workflow)


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: str,
    session: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
):
    """Get workflow details."""
    from sqlalchemy import select

    query = select(Workflow).where(
        (Workflow.id == workflow_id) & (Workflow.tenant_id == tenant_id)
    )
    result = await session.execute(query)
    workflow = result.scalar_one_or_none()

    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    return WorkflowResponse.model_validate(workflow)


@router.post("/{workflow_id}/execute")
async def execute_workflow(
    workflow_id: str,
    execution_input: ResearchInput,
    session: AsyncSession = Depends(get_db),
    tenant_id: str = Depends(get_tenant_id),
):
    """Execute a workflow."""
    from sqlalchemy import select

    # Get workflow
    query = select(Workflow).where(
        (Workflow.id == workflow_id) & (Workflow.tenant_id == tenant_id)
    )
    result = await session.execute(query)
    workflow = result.scalar_one_or_none()

    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    try:
        # Create and execute workflow
        wf = WorkflowBuilder.create("research_and_verify")
        execution_result = await wf.execute(execution_input.query)

        # Save execution record
        from datetime import datetime

        execution = WorkflowExecution(
            id=str(uuid.uuid4()),
            workflow_id=workflow_id,
            tenant_id=tenant_id,
            status="completed",
            result=json.dumps(execution_result),
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )

        session.add(execution)
        await session.commit()

        return {
            "execution_id": execution.id,
            "workflow_id": workflow_id,
            "status": "completed",
            "result": execution_result,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
