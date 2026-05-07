from __future__ import annotations

import hashlib
import json
from typing import Any, Callable, TypeVar

from src.application.ports.cache import CachePort

T = TypeVar("T")


class QueryCache:
    def __init__(self, cache: CachePort, namespace: str = "query") -> None:
        self._cache = cache
        self._namespace = namespace

    def get_or_set(self, query_name: str, params: dict[str, Any], loader: Callable[[], T], ttl_seconds: int = 300) -> T:
        cache_key = self._build_key(query_name, params)
        hit = self._cache.get(cache_key)
        if hit is not None:
            return hit
        data = loader()
        self._cache.set(cache_key, data, ttl_seconds=ttl_seconds)
        return data

    def _build_key(self, query_name: str, params: dict[str, Any]) -> str:
        serialized = json.dumps(params, sort_keys=True, ensure_ascii=True, default=str)
        digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
        return f"{self._namespace}:{query_name}:{digest}"
