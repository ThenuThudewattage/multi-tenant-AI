"""Redis cache service."""

import json
from typing import Any, Optional

import redis.asyncio as redis

from app.core.config import settings


class RedisService:
    """Redis cache service for state management."""

    _instance: Optional[redis.Redis] = None

    @classmethod
    async def initialize(cls) -> None:
        """Initialize Redis connection."""
        cls._instance = redis.from_url(
            settings.redis_url, encoding="utf8", decode_responses=True
        )

    @classmethod
    async def close(cls) -> None:
        """Close Redis connection."""
        if cls._instance:
            await cls._instance.close()

    @classmethod
    async def get(cls, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not cls._instance:
            raise RuntimeError("Redis not initialized")
        
        value = await cls._instance.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    @classmethod
    async def set(
        cls, key: str, value: Any, ttl: Optional[int] = None
    ) -> bool:
        """Set value in cache."""
        if not cls._instance:
            raise RuntimeError("Redis not initialized")
        
        ttl = ttl or settings.redis_cache_ttl
        json_value = json.dumps(value) if not isinstance(value, str) else value
        await cls._instance.setex(key, ttl, json_value)
        return True

    @classmethod
    async def delete(cls, key: str) -> bool:
        """Delete key from cache."""
        if not cls._instance:
            raise RuntimeError("Redis not initialized")
        
        await cls._instance.delete(key)
        return True

    @classmethod
    async def exists(cls, key: str) -> bool:
        """Check if key exists in cache."""
        if not cls._instance:
            raise RuntimeError("Redis not initialized")
        
        return await cls._instance.exists(key) > 0

    @classmethod
    async def get_many(cls, keys: list[str]) -> dict[str, Any]:
        """Get multiple values from cache."""
        if not cls._instance:
            raise RuntimeError("Redis not initialized")
        
        values = await cls._instance.mget(keys)
        result = {}
        for key, value in zip(keys, values):
            if value:
                try:
                    result[key] = json.loads(value)
                except json.JSONDecodeError:
                    result[key] = value
        return result

    @classmethod
    async def set_many(
        cls, data: dict[str, Any], ttl: Optional[int] = None
    ) -> bool:
        """Set multiple values in cache."""
        if not cls._instance:
            raise RuntimeError("Redis not initialized")
        
        ttl = ttl or settings.redis_cache_ttl
        for key, value in data.items():
            await cls.set(key, value, ttl)
        return True
