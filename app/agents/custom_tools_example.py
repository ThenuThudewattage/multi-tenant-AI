"""Example custom tools that can be registered in the tool registry."""

import asyncio
from typing import Dict, List, Any


async def custom_data_analyzer(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze data and extract insights.

    Example tool showing how to create custom tools for agents.

    Args:
        data: List of data items to analyze

    Returns:
        Analysis results
    """
    await asyncio.sleep(0.1)  # Simulate processing

    return {
        "total_items": len(data),
        "analysis": "Custom analysis complete",
        "summary": "Data processed successfully",
    }


async def external_api_call(endpoint: str, method: str = "GET") -> Dict:
    """
    Make external API calls.

    Args:
        endpoint: API endpoint URL
        method: HTTP method

    Returns:
        API response
    """
    # In production, use httpx for async HTTP
    return {
        "status": 200,
        "endpoint": endpoint,
        "method": method,
        "data": {"mock_response": True},
    }


def text_processor(text: str, action: str = "summarize") -> str:
    """
    Process text with various actions.

    Args:
        text: Input text
        action: Action to perform (summarize, extract, clean)

    Returns:
        Processed text
    """
    if action == "summarize":
        return f"Summary of: {text[:50]}..."
    elif action == "extract":
        return f"Extracted entities from: {text}"
    else:
        return text.strip()


# To register these tools:
# ToolRegistry.register("data_analyzer", custom_data_analyzer)
# ToolRegistry.register("api_call", external_api_call)
# ToolRegistry.register("text_processor", text_processor)
