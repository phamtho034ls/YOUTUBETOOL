from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from src.application.ports.cache import CachePort


@dataclass(slots=True)
class _CacheValue:
    value: Any
    expires_at: float | None


class InMemoryTTLCache(CachePort):
    def __init__(self) -> None:
        self._store: dict[str, _CacheValue] = {}

    def get(self, key: str) -> Any | None:
        item = self._store.get(key)
        if item is None:
            return None
        if item.expires_at is not None and item.expires_at < time.time():
            self._store.pop(key, None)
            return None
        return item.value

    def set(self, key: str, value: Any, ttl_seconds: int | None = None) -> None:
        expires_at = None if ttl_seconds is None else time.time() + max(1, ttl_seconds)
        self._store[key] = _CacheValue(value=value, expires_at=expires_at)
