from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.application.dto.responses import KeywordScoreDTO
from src.infrastructure.errors import RepositoryError
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.models import Keyword, KeywordNicheMap, Video


class KeywordSQLAlchemyRepository:
    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def upsert_keyword_metrics(
        self,
        *,
        topic: str,
        item: KeywordScoreDTO,
        country_code: str = "US",
        status: str = "pending",
    ) -> int:
        try:
            with self._session_manager.transaction() as db:
                existing = db.scalar(
                    select(Keyword).where(
                        Keyword.topic == topic,
                        Keyword.country_code == country_code,
                        Keyword.keyword == item.keyword,
                    )
                )
                if existing is None:
                    existing = Keyword(
                        topic=topic,
                        country_code=country_code,
                        keyword=item.keyword,
                    )
                    db.add(existing)
                existing.score = item.score
                existing.trend_score = item.avg_views_per_day
                existing.stability_score = item.stability_score
                existing.competition_score = item.competition_score
                existing.competition_index = item.competition_index
                existing.avg_views_per_day = item.avg_views_per_day
                existing.views_median = item.views_median
                existing.views_std_dev = item.views_std_dev
                existing.status = status
                db.flush()
                return int(existing.id)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_keywords_for_niche(self, niche_id: int) -> list[dict[str, Any]]:
        try:
            with self._session_manager.transaction() as db:
                stmt = (
                    select(
                        Keyword.id,
                        Keyword.keyword,
                        Keyword.topic,
                        Keyword.score,
                        Keyword.stability_score,
                        Keyword.competition_score,
                        Keyword.competition_index,
                        Keyword.avg_views_per_day,
                        Keyword.views_median,
                        Keyword.views_std_dev,
                        Keyword.status,
                        func.count(Video.id).label("video_count"),
                    )
                    .join(KeywordNicheMap, KeywordNicheMap.keyword_id == Keyword.id)
                    .outerjoin(Video, Video.keyword_id == Keyword.id)
                    .where(KeywordNicheMap.niche_id == niche_id)
                    .group_by(Keyword.id)
                    .order_by(Keyword.score.desc())
                )
                rows = db.execute(stmt).mappings().all()
                return [dict(row) for row in rows]
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_topics(self) -> list[str]:
        try:
            with self._session_manager.transaction() as db:
                rows = db.execute(select(Keyword.topic).distinct().order_by(Keyword.topic.asc())).scalars().all()
                return [str(item) for item in rows]
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
