"""Pydantic schemas for input/output validation."""

from datetime import datetime
from typing import Optional, Any

from pydantic import BaseModel, Field, ConfigDict


class TenantBase(BaseModel):
    """Base tenant schema."""

    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=255, pattern="^[a-z0-9-]+$")


class TenantCreate(TenantBase):
    """Schema for tenant creation."""

    pass


class TenantResponse(TenantBase):
    """Schema for tenant response."""

    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WorkflowBase(BaseModel):
    """Base workflow schema."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)


class WorkflowCreate(WorkflowBase):
    """Schema for workflow creation."""

    pass


class WorkflowResponse(WorkflowBase):
    """Schema for workflow response."""

    id: str
    tenant_id: str
    state: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WorkflowExecutionInput(BaseModel):
    """Input schema for workflow execution."""

    workflow_id: str = Field(..., description="Workflow ID to execute")
    context: Optional[dict] = Field(None, description="Execution context data")

    model_config = ConfigDict(from_attributes=True)


class WorkflowExecutionResponse(BaseModel):
    """Response schema for workflow execution."""

    execution_id: str
    workflow_id: str
    status: str
    result: Optional[dict] = None
    error: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AgentBase(BaseModel):
    """Base agent schema."""

    name: str = Field(..., min_length=1, max_length=255)
    agent_type: str = Field(..., description="Type of agent (researcher, reviewer, etc.)")
    config: Optional[dict] = Field(default_factory=dict)


class AgentCreate(AgentBase):
    """Schema for agent creation."""

    pass


class AgentResponse(AgentBase):
    """Schema for agent response."""

    id: str
    tenant_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ToolDefinition(BaseModel):
    """Tool definition schema."""

    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")
    module_path: str = Field(..., description="Python module path")
    function_name: str = Field(..., description="Function name in module")
    parameters: dict = Field(default_factory=dict, description="Function parameters")


class ToolRegistryCreate(ToolDefinition):
    """Schema for registering a tool."""

    pass


class ToolRegistryResponse(ToolDefinition):
    """Schema for tool registry response."""

    id: str
    tenant_id: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResearchInput(BaseModel):
    """Input schema for research task."""

    query: str = Field(..., description="Research query")
    max_tokens: int = Field(default=2000, ge=100, le=4000)
    model_config = ConfigDict(from_attributes=True)


class ReviewResult(BaseModel):
    """Output schema for review result."""

    is_approved: bool
    feedback: str
    brand_voice_score: float = Field(..., ge=0.0, le=1.0)
    model_config = ConfigDict(from_attributes=True)


class ErrorResponse(BaseModel):
    """Error response schema."""

    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(from_attributes=True)
