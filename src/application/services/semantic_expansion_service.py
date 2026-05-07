from __future__ import annotations

import math

from src.application.ports.embedding_gateway import EmbeddingGateway
from src.domain.services.intent_domain_service import INTENT_LABELS


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class SemanticExpansionService:
    def __init__(self, embedding_gateway: EmbeddingGateway) -> None:
        self._embedding_gateway = embedding_gateway

    def expand(
        self,
        *,
        topic: str,
        country_name: str,
        seed_keywords: list[str],
        target_count: int,
    ) -> list[str]:
        seeds = list(dict.fromkeys([value.strip() for value in seed_keywords if value.strip()]))
        if not seeds:
            return []
        templates: list[str] = []
        for seed in seeds[: min(20, len(seeds))]:
            for intent in INTENT_LABELS:
                templates.append(f"{seed} {intent} {country_name}")
        candidates = list(dict.fromkeys([*seeds, *templates]))
        vectors = self._embedding_gateway.embed_texts(candidates)
        if not vectors or len(vectors) != len(candidates):
            return candidates[:target_count]

        seed_vectors = vectors[: len(seeds)]
        scores: list[tuple[str, float]] = []
        for keyword, vec in zip(candidates, vectors):
            sim = max((_cosine(vec, seed_vec) for seed_vec in seed_vectors), default=0.0)
            novelty = 1.0 - min(1.0, sum(token in keyword.lower() for token in ("best", "top", "cheap")) / 3.0)
            scores.append((keyword, (0.75 * sim) + (0.25 * novelty)))
        ranked = [item[0] for item in sorted(scores, key=lambda row: row[1], reverse=True)]
        return ranked[:target_count]
