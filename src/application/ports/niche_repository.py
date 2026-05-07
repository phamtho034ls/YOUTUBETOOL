from __future__ import annotations

from typing import Any, Protocol


class NicheRepository(Protocol):
    def clear_niches_for_topic(self, topic: str) -> None: ...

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
    ) -> int: ...

    def map_keywords_to_niche(self, niche_id: int, keyword_ids: list[int]) -> None: ...

    def list_niches(
        self,
        *,
        topic: str | None,
        country_code: str | None,
        min_score: float,
        min_stability: float,
        max_competition: float,
        order_by: str,
    ) -> list[dict[str, Any]]: ...

    def update_niche_status(self, niche_id: int, status: str) -> None: ...
