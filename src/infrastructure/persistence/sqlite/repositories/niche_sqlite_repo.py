from __future__ import annotations

from typing import Any

from autokey.storage import db
from src.infrastructure.errors import RepositoryError


class NicheSQLiteRepository:
    def clear_niches_for_topic(self, topic: str) -> None:
        try:
            db.clear_niches_for_topic(topic)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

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
        try:
            return db.upsert_niche(
                topic=topic,
                name=name,
                score=score,
                stability_score=stability_score,
                competition_score=competition_score,
                competition_index=competition_index,
                gold_candidate=gold_candidate,
                number_of_keywords=number_of_keywords,
                status=status,
            )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def map_keywords_to_niche(self, niche_id: int, keyword_ids: list[int]) -> None:
        try:
            db.map_keywords_to_niche(niche_id, keyword_ids)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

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
        try:
            return db.list_niches(
                topic=topic,
                min_score=min_score,
                min_stability=min_stability,
                max_competition=max_competition,
                order_by=order_by,
            )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def update_niche_status(self, niche_id: int, status: str) -> None:
        try:
            db.update_niche_status(niche_id, status)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
