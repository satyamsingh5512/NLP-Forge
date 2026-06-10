import json
import logging
from typing import Any

import redis.asyncio as aioredis

logger = logging.getLogger(__name__)


class CacheClient:
    def __init__(self) -> None:
        self._client: aioredis.Redis | None = None
        self.available: bool = False

    async def connect(self, url: str) -> None:
        try:
            client = aioredis.from_url(url, decode_responses=True, socket_connect_timeout=2)
            await client.ping()
            self._client = client
            self.available = True
            logger.info("Redis connected: %s", url)
        except Exception as exc:
            logger.warning("Redis unavailable, caching disabled: %s", exc)
            self.available = False

    async def get(self, key: str) -> Any | None:
        if not self.available or self._client is None:
            return None
        try:
            value = await self._client.get(key)
            return json.loads(value) if value else None
        except Exception:
            return None

    async def set(self, key: str, value: Any, ttl: int) -> None:
        if not self.available or self._client is None:
            return
        try:
            await self._client.set(key, json.dumps(value), ex=ttl)
        except Exception:
            pass

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
