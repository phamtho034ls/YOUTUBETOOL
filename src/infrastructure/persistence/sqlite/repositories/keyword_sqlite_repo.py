from __future__ import annotations

from typing import Any

from autokey.storage import db
from src.application.dto.responses import KeywordScoreDTO
from src.infrastructure.errors import RepositoryError


class KeywordSQLiteRepository:
    def upsert_keyword_metrics(
        self,
        *,
        topic: str,
        item: KeywordScoreDTO,
        country_code: str = "US",
        status: str = "pending",
    ) -> int:
        try:
            return db.upsert_keyword_metrics(
                topic=topic,
                keyword=item.keyword,
                score=item.score,
                stability_score=item.stability_score,
                competition_score=item.competition_score,
                competition_index=item.competition_index,
                avg_views_per_day=item.avg_views_per_day,
                views_median=item.views_median,
                views_std_dev=item.views_std_dev,
                trend_score=item.avg_views_per_day,
                status=status,
            )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_keywords_for_niche(self, niche_id: int) -> list[dict[str, Any]]:
        try:
            return db.list_keywords_for_niche(niche_id)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_topics(self) -> list[str]:
        try:
            return db.list_topics()
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
