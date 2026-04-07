"""Tool Registry pattern for managing available tools."""

import importlib
import inspect
from typing import Any, Callable, Optional

from app.models import ToolRegistry
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select


class ToolRegistry:
    """
    Centralized tool registry for managing available tools/functions.
    Tools can be registered and dynamically invoked by agents.
    """

    _tools: dict[str, Callable] = {}

    @classmethod
    def register(cls, name: str, func: Callable) -> None:
        """
        Register a function as a tool.

        Args:
            name: Tool name for identification
            func: Callable to register as tool
        """
        cls._tools[name] = func

    @classmethod
    def register_from_module(cls, module_path: str, function_name: str) -> bool:
        """
        Register a tool by importing from module path.

        Args:
            module_path: Python module path (e.g., 'app.tools.search')
            function_name: Function name in module

        Returns:
            True if successful, False otherwise
        """
        try:
            module = importlib.import_module(module_path)
            func = getattr(module, function_name)
            if callable(func):
                cls.register(f"{module_path}.{function_name}", func)
                return True
        except (ImportError, AttributeError) as e:
            print(f"Error registering tool: {e}")
            return False
        return False

    @classmethod
    def get_tool(cls, name: str) -> Optional[Callable]:
        """Get registered tool by name."""
        return cls._tools.get(name)

    @classmethod
    def list_tools(cls) -> dict[str, dict]:
        """List all registered tools with metadata."""
        tools = {}
        for name, func in cls._tools.items():
            sig = inspect.signature(func)
            tools[name] = {
                "description": func.__doc__ or "No description",
                "parameters": {
                    param_name: {
                        "type": str(param.annotation),
                        "default": param.default,
                    }
                    for param_name, param in sig.parameters.items()
                },
            }
        return tools

    @classmethod
    async def invoke_tool(cls, name: str, **kwargs) -> Any:
        """
        Invoke a registered tool.

        Args:
            name: Tool name
            **kwargs: Tool arguments

        Returns:
            Tool return value
        """
        tool = cls.get_tool(name)
        if not tool:
            raise ValueError(f"Tool '{name}' not found")

        # Check if function is async
        if inspect.iscoroutinefunction(tool):
            return await tool(**kwargs)
        else:
            return tool(**kwargs)

    @classmethod
    async def load_tenant_tools(
        cls, session: AsyncSession, tenant_id: str
    ) -> None:
        """
        Load all active tools for a tenant from database.

        Args:
            session: Database session
            tenant_id: Tenant ID
        """
        from app.models import ToolRegistry as ToolRegistryModel

        query = select(ToolRegistryModel).where(
            (ToolRegistryModel.tenant_id == tenant_id)
            & (ToolRegistryModel.is_active == True)
        )
        result = await session.execute(query)
        tools = result.scalars().all()

        for tool in tools:
            cls.register_from_module(tool.module_path, tool.function_name)


# Built-in tools
def search_web(query: str, max_results: int = 5) -> list[dict]:
    """
    Mock web search tool.

    Args:
        query: Search query
        max_results: Maximum results to return

    Returns:
        List of search results
    """
    return [
        {
            "title": f"Result {i + 1} for '{query}'",
            "url": f"https://example.com/result-{i+1}",
            "snippet": f"This is a mock search result for query: {query}",
        }
        for i in range(max_results)
    ]


def calculate(expression: str) -> float:
    """
    Evaluate a mathematical expression.

    Args:
        expression: Mathematical expression (e.g., '2 + 2')

    Returns:
        Calculation result
    """
    try:
        return float(eval(expression))
    except Exception as e:
        raise ValueError(f"Invalid expression: {e}")


def get_current_time() -> str:
    """Get current time."""
    from datetime import datetime

    return datetime.utcnow().isoformat()


# Register built-in tools
ToolRegistry.register("search_web", search_web)
ToolRegistry.register("calculate", calculate)
ToolRegistry.register("get_current_time", get_current_time)
