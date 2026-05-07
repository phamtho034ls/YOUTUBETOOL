from __future__ import annotations

from autokey.analyzer import YouTubeAnalyzer
from src.application.dto.responses import VideoDTO
from src.infrastructure.clients.youtube_client import RetryYouTubeClient
from src.infrastructure.clients.youtube_quota_manager import YouTubeQuotaManager


class YouTubeAnalyzerGateway:
    def __init__(
        self,
        *,
        analyzer: YouTubeAnalyzer | None = None,
        retry_client: RetryYouTubeClient | None = None,
        quota_manager: YouTubeQuotaManager | None = None,
    ) -> None:
        self._analyzer = analyzer or YouTubeAnalyzer()
        self._retry = retry_client or RetryYouTubeClient()
        self._quota_manager = quota_manager

    def fetch_keyword_videos(
        self,
        keyword: str,
        *,
        max_results: int,
        orders: tuple[str, ...],
        region_code: str,
        months_back: int,
    ) -> list[VideoDTO]:
        if self._quota_manager is not None:
            # search.list is 100 units per call, videos.list is 1 unit.
            estimated_units = max(1, len(orders)) * 100 + 1
            self._quota_manager.consume(estimated_units, reason="fetch_keyword_videos")

        def _operation() -> list[VideoDTO]:
            rows = self._analyzer.fetch_keyword_videos(
                keyword=keyword,
                max_results=max_results,
                orders=orders,
                region_code=region_code,
                months_back=months_back,
            )
            return [VideoDTO.model_validate(row.model_dump()) for row in rows]

        return self._retry.run(_operation)
