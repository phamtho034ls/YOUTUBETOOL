from __future__ import annotations

from datetime import date

from src.infrastructure.errors import RepositoryError
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.models import TrendSnapshot


class TrendSnapshotSQLAlchemyRepository:
    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def create_keyword_snapshot(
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
        run_id: int | None = None,
    ) -> int:
        try:
            with self._session_manager.transaction() as db:
                row = TrendSnapshot(
                    run_id=run_id,
                    keyword_id=keyword_id,
                    topic=topic,
                    country_code=country_code,
                    snapshot_date=snapshot_date,
                    score=score,
                    avg_views_per_day=avg_views_per_day,
                    stability_index=stability_index,
                    competition_index=competition_index,
                )
                db.add(row)
                db.flush()
                return int(row.id)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
