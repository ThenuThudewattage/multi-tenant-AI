#!/usr/bin/env python3
"""Test PostgreSQL connection with asyncpg."""

import asyncio
import asyncpg
import sys

async def test_connection():
    """Test async PostgreSQL connection."""
    try:
        # Try different connection strings
        connection_strings = [
            "postgresql://postgres:postgres@localhost:5432/agentic_ai",
            "postgresql://postgres:postgres@127.0.0.1:5432/agentic_ai",
            "postgresql://postgres@localhost:5432/agentic_ai",
            "postgresql://postgres@127.0.0.1:5432/agentic_ai",
        ]
        
        for conn_str in connection_strings:
            print(f"\n[TEST] Attempting: {conn_str}")
            try:
                # Parse the connection string
                conn = await asyncpg.connect(conn_str)
                result = await conn.fetchval("SELECT 1")
                await conn.close()
                print(f"✓ SUCCESS: Connection worked! Result: {result}")
                return True
            except Exception as e:
                print(f"✗ FAILED: {type(e).__name__}: {e}")
        
        return False
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_connection())
    sys.exit(0 if success else 1)
