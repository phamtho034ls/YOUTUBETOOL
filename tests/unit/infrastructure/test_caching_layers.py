from __future__ import annotations

from src.infrastructure.caching.embedding_cache import EmbeddingCacheGateway
from src.infrastructure.caching.memory_cache import InMemoryTTLCache
from src.infrastructure.caching.query_cache import QueryCache


class _FakeEmbeddingGateway:
    def __init__(self) -> None:
        self.calls = 0

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        self.calls += 1
        return [[float(len(text))] for text in texts]


def test_query_cache_reuses_cached_data() -> None:
    cache = InMemoryTTLCache()
    query_cache = QueryCache(cache)
    state = {"calls": 0}

    def _loader() -> list[int]:
        state["calls"] += 1
        return [1, 2, 3]

    first = query_cache.get_or_set("list_numbers", {"scope": "all"}, _loader, ttl_seconds=60)
    second = query_cache.get_or_set("list_numbers", {"scope": "all"}, _loader, ttl_seconds=60)

    assert first == [1, 2, 3]
    assert second == [1, 2, 3]
    assert state["calls"] == 1


def test_embedding_cache_gateway_hits_cache() -> None:
    cache = InMemoryTTLCache()
    fake = _FakeEmbeddingGateway()
    gateway = EmbeddingCacheGateway(inner_gateway=fake, cache=cache, ttl_seconds=120)

    first = gateway.embed_texts(["abc", "hello"])
    second = gateway.embed_texts(["abc", "hello"])

    assert first == second
    assert fake.calls == 1
