from __future__ import annotations

import json
from typing import Any

from src.application.ports.cache import CachePort


class RedisCache(CachePort):
    def __init__(self, redis_url: str) -> None:
        import redis

        self._client = redis.Redis.from_url(redis_url, decode_responses=True)

    def get(self, key: str) -> Any | None:
        payload = self._client.get(key)
        if payload is None:
            return None
        return json.loads(payload)

    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        payload = json.dumps(value, ensure_ascii=True, default=str)
        if ttl_seconds is None:
            self._client.set(name=key, value=payload)
            return
        self._client.setex(name=key, time=max(1, ttl_seconds), value=payload)
