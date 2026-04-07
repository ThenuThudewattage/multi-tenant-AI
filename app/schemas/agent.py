"""Agent schema."""

from pydantic import BaseModel, Field
from typing import Optional, Any


class AgentStateInput(BaseModel):
    """Input for agent workflow state."""

    query: str = Field(..., description="Research query")
    context: Optional[dict] = Field(None, description="Additional context")


class AgentStateOutput(BaseModel):
    """Output state of agent workflow."""

    research_output: Optional[str] = None
    review_output: Optional[dict] = None
    is_verified: bool = False
    brand_voice_alignment: float = 0.0
