from __future__ import annotations

import unittest
from dataclasses import dataclass
from typing import Any

from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.application.dto.responses import ClusterDTO, KeywordScoreDTO, VideoDTO
from src.application.services.niche_discovery_service import NicheDiscoveryService
from src.infrastructure.caching.memory_cache import InMemoryTTLCache


@dataclass
class _FakeNicheResult:
    niche_name: str
    keywords: list[str]
    score: float
    stability_index: float
    competition_index: float
    competition_score: float
    is_gold_candidate: bool


class _FakeMiner:
    def mine_keywords(self, topic: str, *, country_name: str, min_count: int, max_count: int) -> list[str]:
        return [f"{topic} under $50"]


class _FakeYoutube:
    def fetch_keyword_videos(
        self,
        keyword: str,
        *,
        max_results: int,
        orders: tuple[str, ...],
        region_code: str,
        months_back: int,
    ) -> list[VideoDTO]:
        return [
            VideoDTO(
                video_id="v1",
                keyword=keyword,
                title="demo",
                channel_title="ch",
                published_at="2026-01-01T00:00:00Z",
                views=1000,
                days_since_publish=10,
                views_per_day=100.0,
                source_order="relevance",
                url="https://youtube.com/watch?v=v1",
            )
        ]


class _FakeClusterer:
    def cluster_keywords(self, keywords: list[str], *, topic: str) -> list[ClusterDTO]:
        return [ClusterDTO(niche_name=f"{topic} niche", keywords=keywords)]


class _FakeKeywordRepo:
    def upsert_keyword_metrics(
        self,
        *,
        topic: str,
        item: KeywordScoreDTO,
        country_code: str = "US",
        status: str = "pending",
    ) -> int:
        return 1

    def list_keywords_for_niche(self, niche_id: int) -> list[dict[str, Any]]:
        return []

    def list_topics(self) -> list[str]:
        return []


class _FakeVideoRepo:
    def upsert_videos(self, *, keyword_id: int, videos: list[VideoDTO]) -> None:
        return None

    def list_videos_for_keyword(self, keyword_id: int) -> list[dict[str, Any]]:
        return []

    def set_video_selected(self, video_row_id: int, selected: bool) -> None:
        return None


class _FakeNicheRepo:
    def clear_niches_for_topic(self, topic: str) -> None:
        return None

    def upsert_niche(
        self,
        *,
        topic: str,
        name: str,
        score: float,
        stability_score: float,
        competition_score: float,
        competition_index: float,
        gold_candidate: bool,
        number_of_keywords: int,
        country_code: str = "US",
        status: str = "pending",
    ) -> int:
        return 1

    def map_keywords_to_niche(self, niche_id: int, keyword_ids: list[int]) -> None:
        return None

    def list_niches(
        self,
        *,
        topic: str | None,
        country_code: str | None = None,
        min_score: float,
        min_stability: float,
        max_competition: float,
        order_by: str,
    ) -> list[dict[str, Any]]:
        return []

    def update_niche_status(self, niche_id: int, status: str) -> None:
        return None


class TestNicheDiscoveryService(unittest.TestCase):
    def test_run_returns_typed_response(self) -> None:
        service = NicheDiscoveryService(
            miner=_FakeMiner(),
            youtube=_FakeYoutube(),
            clusterer=_FakeClusterer(),
            keyword_repo=_FakeKeywordRepo(),
            video_repo=_FakeVideoRepo(),
            niche_repo=_FakeNicheRepo(),
            cache=InMemoryTTLCache(),
        )
        response = service.run(
            NicheDiscoveryRequestDTO(
                topic="smart home",
                country_name="United States",
                country_code="US",
                min_keywords=1,
                max_keywords=3,
                max_results_per_order=1,
            )
        )
        self.assertEqual(response.country_code, "US")
        self.assertGreaterEqual(response.keywords_discovered, 1)


if __name__ == "__main__":
    unittest.main()
