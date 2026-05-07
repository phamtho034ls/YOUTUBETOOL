from __future__ import annotations

import hashlib
import json
from typing import Any

from src.application.ports.cache import CachePort
from src.application.ports.embedding_gateway import EmbeddingGateway


class EmbeddingCacheGateway(EmbeddingGateway):
    def __init__(self, inner_gateway: EmbeddingGateway, cache: CachePort, ttl_seconds: int = 3600) -> None:
        self._inner_gateway = inner_gateway
        self._cache = cache
        self._ttl_seconds = ttl_seconds

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        results: list[list[float] | None] = [None] * len(texts)
        misses: list[str] = []
        miss_indices: list[int] = []
        for idx, text in enumerate(texts):
            key = self._cache_key(text)
            hit = self._cache.get(key)
            if isinstance(hit, list):
                results[idx] = [float(value) for value in hit]
                continue
            misses.append(text)
            miss_indices.append(idx)
        if misses:
            new_vectors = self._inner_gateway.embed_texts(misses)
            for miss_idx, vector in enumerate(new_vectors):
                index = miss_indices[miss_idx]
                text = misses[miss_idx]
                results[index] = vector
                self._cache.set(self._cache_key(text), vector, ttl_seconds=self._ttl_seconds)
        return [vector if vector is not None else [] for vector in results]

    @staticmethod
    def _cache_key(text: str) -> str:
        payload = json.dumps({"text": text}, ensure_ascii=True, sort_keys=True)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        return f"embedding:{digest}"
