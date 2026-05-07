from __future__ import annotations

from datetime import date
from typing import Protocol


class SemanticInsightRepository(Protocol):
    def list_recent_keyword_scores(self, *, topic: str, country_code: str, keyword: str, limit: int = 12) -> list[float]: ...

    def save_intent_signal(
        self,
        *,
        keyword_id: int,
        topic: str,
        country_code: str,
        intent: str,
        confidence: float,
    ) -> None: ...

    def save_trend_snapshot(
        self,
        *,
        keyword_id: int,
        topic: str,
        country_code: str,
        snapshot_date: date,
        score: float,
        avg_views_per_day: float,
        stability_index: float,
        competition_index: float,
        niche_id: int | None = None,
    ) -> None: ...

    def save_competition_snapshot(
        self,
        *,
        niche_id: int,
        topic: str,
        country_code: str,
        channel_dominance: float,
        upload_frequency: float,
        authority_concentration: float,
        small_creator_opportunity: float,
    ) -> None: ...

    def save_monetization_snapshot(
        self,
        *,
        niche_id: int,
        topic: str,
        country_code: str,
        affiliate_potential: float,
        sponsorship_potential: float,
        cpm_estimation: float,
        evergreen_score: float,
    ) -> None: ...

    def save_niche_explanation(
        self,
        *,
        niche_id: int,
        topic: str,
        country_code: str,
        lifecycle_stage: str,
        ease_to_enter: float,
        long_term_opportunity: float,
        content_scalability: float,
        final_score: float,
        why_high: str,
        competition_reason: str,
        opportunities: str,
    ) -> None: ...

    def get_latest_niche_explanation(self, *, niche_id: int) -> dict[str, float | str] | None: ...

    def list_niche_intents(self, *, niche_id: int) -> list[str]: ...
