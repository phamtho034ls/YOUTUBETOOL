from __future__ import annotations

from typing import Protocol

from src.application.dto.responses import VideoDTO


class YouTubeGateway(Protocol):
    def fetch_keyword_videos(
        self,
        keyword: str,
        *,
        max_results: int,
        orders: tuple[str, ...],
        region_code: str,
        months_back: int,
    ) -> list[VideoDTO]: ...
