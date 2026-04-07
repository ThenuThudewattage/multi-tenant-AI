"""LangGraph workflow definition."""

import json
import uuid
from typing import Optional

from app.agents.nodes import AgentState, ResearchNode, ReviewNode
from app.services.redis_service import RedisService


class ResearchAndVerifyWorkflow:
    """
    LangGraph-inspired state machine for Research-and-Verify workflow.
    
    This implements a simple workflow with two nodes:
    1. Researcher: Generates research/analysis
    2. Reviewer: Validates against brand voice guidelines
    """

    def __init__(self, workflow_id: Optional[str] = None):
        """Initialize workflow."""
        self.workflow_id = workflow_id or str(uuid.uuid4())
        self.state: AgentState = {
            "query": "",
            "research_output": None,
            "review_output": None,
            "is_verified": False,
            "verification_score": 0.0,
            "error": None,
        }

    async def execute(self, query: str, context: Optional[dict] = None) -> dict:
        """
        Execute the research and verify workflow.

        Args:
            query: Research query
            context: Additional execution context

        Returns:
            Final workflow state
        """
        # Initialize state
        self.state["query"] = query

        # Step 1: Research
        self.state = await ResearchNode.execute(self.state)
        if self.state.get("error"):
            return self._finalize_state()

        # Step 2: Review
        self.state = await ReviewNode.execute(self.state)

        # Store execution in cache
        await self._cache_execution()

        return self._finalize_state()

    async def _cache_execution(self) -> None:
        """Cache workflow execution for audit trail."""
        cache_key = f"workflow_execution:{self.workflow_id}"
        await RedisService.set(cache_key, self.state, ttl=86400)  # 24 hours

    def _finalize_state(self) -> dict:
        """Prepare final state for response."""
        return {
            "workflow_id": self.workflow_id,
            "query": self.state.get("query"),
            "research": self.state.get("research_output"),
            "review": self.state.get("review_output"),
            "is_verified": self.state.get("is_verified"),
            "verification_score": self.state.get("verification_score"),
            "error": self.state.get("error"),
        }

    @staticmethod
    async def get_from_cache(workflow_id: str) -> Optional[dict]:
        """Retrieve cached workflow execution."""
        cache_key = f"workflow_execution:{workflow_id}"
        return await RedisService.get(cache_key)


class WorkflowBuilder:
    """Factory for creating workflow instances."""

    WORKFLOW_TYPES = {
        "research_and_verify": ResearchAndVerifyWorkflow,
    }

    @classmethod
    def create(cls, workflow_type: str, workflow_id: Optional[str] = None):
        """
        Create workflow instance.

        Args:
            workflow_type: Type of workflow
            workflow_id: Optional workflow ID

        Returns:
            Workflow instance
        """
        workflow_class = cls.WORKFLOW_TYPES.get(workflow_type)
        if not workflow_class:
            raise ValueError(f"Unknown workflow type: {workflow_type}")

        return workflow_class(workflow_id)
