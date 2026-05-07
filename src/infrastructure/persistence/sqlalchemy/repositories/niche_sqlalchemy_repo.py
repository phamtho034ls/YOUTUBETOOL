from __future__ import annotations

from typing import Any

from sqlalchemy import delete, select

from src.infrastructure.errors import RepositoryError
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.models import KeywordNicheMap, Niche


class NicheSQLAlchemyRepository:
    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def clear_niches_for_topic(self, topic: str) -> None:
        try:
            with self._session_manager.transaction() as db:
                niche_ids = db.execute(select(Niche.id).where(Niche.topic == topic)).scalars().all()
                if niche_ids:
                    db.execute(delete(KeywordNicheMap).where(KeywordNicheMap.niche_id.in_(list(niche_ids))))
                db.execute(delete(Niche).where(Niche.topic == topic))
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
            with self._session_manager.transaction() as db:
                existing = db.scalar(
                    select(Niche).where(
                        Niche.topic == topic,
                        Niche.country_code == country_code,
                        Niche.name == name,
                    )
                )
                if existing is None:
                    existing = Niche(topic=topic, country_code=country_code, name=name)
                    db.add(existing)
                existing.score = score
                existing.stability_score = stability_score
                existing.competition_score = competition_score
                existing.competition_index = competition_index
                existing.gold_candidate = gold_candidate
                existing.number_of_keywords = number_of_keywords
                existing.status = status
                db.flush()
                return int(existing.id)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def map_keywords_to_niche(self, niche_id: int, keyword_ids: list[int]) -> None:
        try:
            with self._session_manager.transaction() as db:
                db.execute(delete(KeywordNicheMap).where(KeywordNicheMap.niche_id == niche_id))
                for keyword_id in keyword_ids:
                    db.add(KeywordNicheMap(niche_id=niche_id, keyword_id=keyword_id))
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
            sort_map = {
                "score": Niche.score,
                "stability_score": Niche.stability_score,
                "competition_score": Niche.competition_score,
                "created_at": Niche.created_at,
            }
            sort_column = sort_map.get(order_by, Niche.score)
            with self._session_manager.transaction() as db:
                stmt = (
                    select(Niche)
                    .where(
                        Niche.score >= min_score,
                        Niche.stability_score >= min_stability,
                        Niche.competition_index <= max_competition,
                    )
                    .order_by(sort_column.desc())
                )
                if topic:
                    stmt = stmt.where(Niche.topic == topic)
                if country_code:
                    stmt = stmt.where(Niche.country_code == country_code)
                rows = db.execute(stmt).scalars().all()
                return [
                    {
                        "id": item.id,
                        "name": item.name,
                        "topic": item.topic,
                        "country_code": item.country_code,
                        "score": item.score,
                        "stability_score": item.stability_score,
                        "competition_score": item.competition_score,
                        "competition_index": item.competition_index,
                        "gold_candidate": bool(item.gold_candidate),
                        "number_of_keywords": item.number_of_keywords,
                        "created_at": item.created_at.isoformat() if item.created_at else "",
                        "status": item.status,
                    }
                    for item in rows
                ]
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def update_niche_status(self, niche_id: int, status: str) -> None:
        try:
            with self._session_manager.transaction() as db:
                row = db.scalar(select(Niche).where(Niche.id == niche_id))
                if row is None:
                    return
                row.status = status
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
