"""
Pipeline V2: topic -> niche discovery -> niche scoring -> database storage.
"""

from __future__ import annotations

from dataclasses import dataclass

from autokey.analyzer import DEFAULT_ORDERS
from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.infrastructure.di.container import build_container


@dataclass
class NicheDiscoveryResult:
    topic: str
    country_code: str
    country_name: str
    months_back: int
    keywords_discovered: int
    videos_indexed: int
    niches_discovered: int
    gold_candidates: int


def run_niche_discovery(
    topic: str,
    *,
    country_code: str = "US",
    country_name: str = "United States",
    months_back: int = 3,
    min_keywords: int = 100,
    max_keywords: int = 300,
    max_results_per_order: int = 6,
    orders: tuple[str, ...] = DEFAULT_ORDERS,
) -> NicheDiscoveryResult:
    container = build_container()
    response = container.discovery_service.run(
        NicheDiscoveryRequestDTO(
            topic=topic,
            country_code=country_code,
            country_name=country_name,
            months_back=months_back,
            min_keywords=min_keywords,
            max_keywords=max_keywords,
            max_results_per_order=max_results_per_order,
            orders=orders,
        )
    )
    return NicheDiscoveryResult(
        topic=response.topic,
        country_code=response.country_code,
        country_name=response.country_name,
        months_back=response.months_back,
        keywords_discovered=response.keywords_discovered,
        videos_indexed=response.videos_indexed,
        niches_discovered=response.niches_discovered,
        gold_candidates=response.gold_candidates,
    )
