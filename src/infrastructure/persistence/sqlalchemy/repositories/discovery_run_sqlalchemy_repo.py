from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select

from src.infrastructure.errors import RepositoryError
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.models import DiscoveryRun


class DiscoveryRunSQLAlchemyRepository:
    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def create_run(
        self,
        *,
        topic: str,
        country_code: str,
        country_name: str,
        months_back: int,
        min_keywords: int,
        max_keywords: int,
        max_results_per_order: int,
    ) -> int:
        try:
            with self._session_manager.transaction() as db:
                row = DiscoveryRun(
                    topic=topic,
                    country_code=country_code,
                    country_name=country_name,
                    months_back=months_back,
                    min_keywords=min_keywords,
                    max_keywords=max_keywords,
                    max_results_per_order=max_results_per_order,
                    status="running",
                )
                db.add(row)
                db.flush()
                return int(row.id)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def complete_run(
        self,
        run_id: int,
        *,
        keywords_discovered: int,
        videos_indexed: int,
        niches_discovered: int,
        gold_candidates: int,
        status: str = "completed",
        error_message: str | None = None,
    ) -> None:
        try:
            with self._session_manager.transaction() as db:
                row = db.scalar(select(DiscoveryRun).where(DiscoveryRun.id == run_id))
                if row is None:
                    return
                row.keywords_discovered = keywords_discovered
                row.videos_indexed = videos_indexed
                row.niches_discovered = niches_discovered
                row.gold_candidates = gold_candidates
                row.status = status
                row.error_message = error_message
                row.completed_at = datetime.now(timezone.utc)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
