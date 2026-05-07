from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select

from src.application.dto.responses import VideoDTO
from src.infrastructure.errors import RepositoryError
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.models import Video


def _parse_published_at(value: str) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


class VideoSQLAlchemyRepository:
    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def upsert_videos(self, *, keyword_id: int, videos: list[VideoDTO]) -> None:
        try:
            with self._session_manager.transaction() as db:
                for video in videos:
                    existing = db.scalar(
                        select(Video).where(Video.keyword_id == keyword_id, Video.video_id == video.video_id)
                    )
                    selected_value = existing.selected if existing is not None else False
                    if existing is None:
                        existing = Video(keyword_id=keyword_id, video_id=video.video_id)
                        db.add(existing)
                    existing.title = video.title
                    existing.url = video.url
                    existing.channel_title = video.channel_title
                    existing.views = int(video.views)
                    existing.published_at = _parse_published_at(video.published_at)
                    existing.days_since_publish = int(video.days_since_publish)
                    existing.views_per_day = float(video.views_per_day)
                    existing.score = float(video.views_per_day)
                    existing.selected = selected_value
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_videos_for_keyword(self, keyword_id: int) -> list[dict[str, Any]]:
        try:
            with self._session_manager.transaction() as db:
                rows = db.execute(
                    select(Video)
                    .where(Video.keyword_id == keyword_id)
                    .order_by(Video.views_per_day.desc(), Video.views.desc())
                ).scalars()
                output: list[dict[str, Any]] = []
                for row in rows:
                    output.append(
                        {
                            "id": row.id,
                            "keyword_id": row.keyword_id,
                            "video_id": row.video_id,
                            "title": row.title,
                            "url": row.url,
                            "channel_title": row.channel_title,
                            "views": row.views,
                            "published_at": row.published_at.isoformat() if row.published_at else "",
                            "days_since_publish": row.days_since_publish,
                            "views_per_day": row.views_per_day,
                            "score": row.score,
                            "selected": bool(row.selected),
                        }
                    )
                return output
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def set_video_selected(self, video_row_id: int, selected: bool) -> None:
        try:
            with self._session_manager.transaction() as db:
                row = db.scalar(select(Video).where(Video.id == video_row_id))
                if row is None:
                    return
                row.selected = bool(selected)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
