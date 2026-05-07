from __future__ import annotations

from typing import Protocol

from src.application.dto.responses import ClusterDTO


class ClusteringGateway(Protocol):
    def cluster_keywords(self, keywords: list[str], *, topic: str) -> list[ClusterDTO]: ...
