import json
import logging
from typing import Any
import redis.asyncio as aioredis

logger = logging.getLogger("backend.cache")

# Global Redis client instance
redis_client: aioredis.Redis | None = None
CACHE_TTL_SECONDS = 300  # 5 minutes


async def init_redis(redis_url: str = "redis://localhost:6379/0") -> aioredis.Redis:
    global redis_client
    redis_client = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
    return redis_client


async def close_redis() -> None:
    global redis_client
    if redis_client:
        await redis_client.aclose()
        redis_client = None


async def get_cached(key: str) -> dict[str, Any] | None:
    """Retrieve and deserialize JSON data from Redis cache."""
    if not redis_client:
        return None
    try:
        cached_data = await redis_client.get(key)
        if cached_data:
            return json.loads(cached_data)
    except Exception as exc:
        logger.warning(f"Redis get failed for key '{key}': {exc}")
    return None


async def set_cached(key: str, data: dict[str, Any], ttl: int = CACHE_TTL_SECONDS) -> None:
    """Serialize and store JSON data into Redis cache with a TTL."""
    if not redis_client:
        return
    try:
        serialized = json.dumps(data)
        await redis_client.set(key, serialized, ex=ttl)
    except Exception as exc:
        logger.warning(f"Redis set failed for key '{key}': {exc}")
