"""
YouTube keyword hunter (metadata only).

This module only searches YouTube Data API and never downloads media.
"""

from __future__ import annotations

import logging
from typing import Any

from autokey.analyzer import YouTubeAnalyzer, YouTubeVideoMetadata

logger = logging.getLogger(__name__)


class HunterService:
    """Search helper dedicated to keyword-level video discovery."""

    def __init__(self, analyzer: YouTubeAnalyzer | None = None) -> None:
        self._analyzer = analyzer or YouTubeAnalyzer()

    def search_videos(self, keyword: str, max_results: int = 10) -> list[YouTubeVideoMetadata]:
        """Return top videos for a keyword from YouTube Data API."""
        clean_keyword = (keyword or "").strip()
        if not clean_keyword:
            return []
        return self._analyzer.fetch_keyword_videos(clean_keyword, max_results=max_results)

    def search_videos_as_dict(self, keyword: str, max_results: int = 10) -> list[dict[str, Any]]:
        """Compatibility shape for callers that prefer plain dict objects."""
        videos = self.search_videos(keyword, max_results=max_results)
        return [video.model_dump() for video in videos]
