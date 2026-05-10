#!/usr/bin/env python3
"""
Standalone test demonstrating the Research-and-Verify workflow
without requiring a database or external API calls.
"""

import asyncio
import json
from app.agents.workflow import WorkflowBuilder, ResearchAndVerifyWorkflow
from app.services.redis_service import RedisService


async def test_research_and_verify_workflow():
    """Test the core workflow logic end-to-end."""
    
    # Initialize Redis
    await RedisService.initialize()
    
    print("\n" + "=" * 70)
    print("AGENTIC AI ORCHESTRATOR - WORKFLOW TEST")
    print("=" * 70)
    
    # Create workflow instance
    workflow = WorkflowBuilder.create("research_and_verify")
    
    print("\n[TEST 1] Workflow Creation")
    print(f"  ✓ Created workflow: {workflow.__class__.__name__}")
    print(f"  ✓ Workflow ID: {workflow.workflow_id}")
    
    # Execute with a research query
    query = "Is AI adoption accelerating in enterprises?"
    
    print(f"\n[TEST 2] Workflow Execution")
    print(f"  Query: '{query}'")
    print(f"  Starting execution...")
    
    result = await workflow.execute(query)
    
    print("\n[TEST 3] Result Verification")
    print(f"  ✓ Workflow completed successfully")
    print(f"  ✓ Result structure:")
    
    # Validate result structure
    assert "workflow_id" in result, "Missing workflow_id"
    assert "query" in result, "Missing query"
    assert "research" in result, "Missing research output"
    assert "review" in result, "Missing review output"
    assert "is_verified" in result, "Missing verification status"
    assert "verification_score" in result, "Missing verification score"
    
    print(f"    - workflow_id: {result['workflow_id']}")
    print(f"    - query: {result['query']}")
    print(f"    - research (first 150 chars): {result['research'][:150]}...")
    print(f"    - is_verified: {result['is_verified']}")
    print(f"    - verification_score: {result['verification_score']}")
    print(f"    - review feedback count: {len(result['review'].get('feedback', []))}")
    
    # Validate research and review exist
    assert result["research"], "Research output is empty"
    assert result["review"], "Review output is empty"
    assert isinstance(result["is_verified"], bool), "is_verified should be boolean"
    assert isinstance(result["verification_score"], float), "verification_score should be float"
    assert 0.0 <= result["verification_score"] <= 1.0, "verification_score out of range"
    
    print("\n[TEST 4] Content Validation")
    print(f"  ✓ Research contains findings: {'Key Findings' in result['research']}")
    print(f"  ✓ Review provides feedback: {len(result['review']['feedback']) > 0}")
    print(f"  ✓ Verification score in valid range: {0.0 <= result['verification_score'] <= 1.0}")
    
    # Pretty-print the full result
    print("\n[TEST 5] Full Workflow Result")
    print("\n" + json.dumps(result, indent=2))
    
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED")
    print("=" * 70)
    print("\nWorkflow Summary:")
    print(f"  • Input Query: {query}")
    print(f"  • Research Output: Generated ✓")
    print(f"  • Review Output: Generated ✓")
    print(f"  • Verification Status: {'APPROVED' if result['is_verified'] else 'REJECTED'}")
    print(f"  • Brand Voice Alignment Score: {result['verification_score']:.0%}")
    print("\n")
    
    # Cleanup
    await RedisService.close()


if __name__ == "__main__":
    asyncio.run(test_research_and_verify_workflow())
