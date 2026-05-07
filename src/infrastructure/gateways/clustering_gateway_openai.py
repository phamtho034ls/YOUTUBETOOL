from __future__ import annotations

from autokey.niche_cluster import cluster_keywords
from src.application.dto.responses import ClusterDTO
from src.infrastructure.errors import ExternalApiError


class ClusteringGatewayOpenAI:
    def cluster_keywords(self, keywords: list[str], *, topic: str) -> list[ClusterDTO]:
        try:
            rows = cluster_keywords(keywords, topic=topic)
            return [ClusterDTO.model_validate(item) for item in rows]
        except Exception as exc:
            raise ExternalApiError(str(exc)) from exc
