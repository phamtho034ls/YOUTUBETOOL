from __future__ import annotations

from typing import Any

from autokey.storage import db
from src.application.dto.responses import VideoDTO
from src.infrastructure.errors import RepositoryError


class VideoSQLiteRepository:
    def upsert_videos(self, *, keyword_id: int, videos: list[VideoDTO]) -> None:
        rows = [
            {
                "video_id": video.video_id,
                "title": video.title,
                "url": video.url,
                "channel_title": video.channel_title,
                "views": video.views,
                "published_at": video.published_at,
                "days_since_publish": video.days_since_publish,
                "views_per_day": video.views_per_day,
                "score": video.views_per_day,
            }
            for video in videos
        ]
        try:
            db.upsert_video_rows(keyword_id=keyword_id, videos=rows)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_videos_for_keyword(self, keyword_id: int) -> list[dict[str, Any]]:
        try:
            return db.list_videos_for_keyword(keyword_id)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def set_video_selected(self, video_row_id: int, selected: bool) -> None:
        try:
            db.set_video_selected(video_row_id, selected)
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
