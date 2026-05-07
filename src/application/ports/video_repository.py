from __future__ import annotations

from typing import Any, Protocol

from src.application.dto.responses import VideoDTO


class VideoRepository(Protocol):
    def upsert_videos(self, *, keyword_id: int, videos: list[VideoDTO]) -> None: ...

    def list_videos_for_keyword(self, keyword_id: int) -> list[dict[str, Any]]: ...

    def set_video_selected(self, video_row_id: int, selected: bool) -> None: ...
