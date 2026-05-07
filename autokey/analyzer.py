"""
Multi-source YouTube analyzer for niche discovery.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from typing import Any

from googleapiclient.discovery import Resource, build
from pydantic import BaseModel, Field

from autokey.env import get_youtube_api_key, load_project_env

logger = logging.getLogger(__name__)

DEFAULT_ORDERS = ("viewCount", "date", "relevance")


def days_since_publish(published_at: str) -> int:
    if not published_at:
        return 365
    try:
        dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
        return max(1, (datetime.now(timezone.utc) - dt).days)
    except ValueError:
        return 365


def months_ago_iso(months_back: int) -> str:
    safe_months = max(1, min(3, int(months_back)))
    cutoff = datetime.now(timezone.utc) - timedelta(days=30 * safe_months)
    # YouTube API expects RFC3339
    return cutoff.replace(microsecond=0).isoformat().replace("+00:00", "Z")


class YouTubeVideoMetadata(BaseModel):
    video_id: str
    keyword: str
    title: str
    channel_title: str
    published_at: str
    views: int = Field(default=0, ge=0)
    days_since_publish: int = Field(default=365, ge=1)
    views_per_day: float = Field(default=0.0, ge=0.0)
    source_order: str = "relevance"
    url: str


@dataclass
class KeywordAnalysis:
    keyword: str
    videos: list[YouTubeVideoMetadata]


class YouTubeAnalyzer:
    """
    Fetches videos from multiple YouTube search strategies, then deduplicates.

    Caching:
    - search cache by (keyword, order, max_results)
    - video detail cache by video_id
    """

    def __init__(self, youtube: Resource | None = None) -> None:
        load_project_env()
        self._youtube = youtube or self._build_client()
        self._search_cache: dict[tuple[str, str, int, str, str], list[str]] = {}
        self._video_cache: dict[str, dict[str, Any]] = {}

    @staticmethod
    @lru_cache(maxsize=1)
    def _build_client() -> Resource:
        api_key = get_youtube_api_key()
        if not api_key:
            raise RuntimeError("Missing YOUTUBE_API_KEY")
        return build("youtube", "v3", developerKey=api_key, cache_discovery=False)

    def _search_video_ids(
        self,
        keyword: str,
        order: str,
        max_results: int,
        region_code: str,
        published_after: str,
    ) -> list[str]:
        cache_key = (keyword, order, max_results, region_code, published_after)
        if cache_key in self._search_cache:
            return list(self._search_cache[cache_key])

        response = (
            self._youtube.search()
            .list(
                part="snippet",
                q=keyword,
                type="video",
                maxResults=max_results,
                order=order,
                regionCode=region_code,
                publishedAfter=published_after,
            )
            .execute()
        )
        ids: list[str] = []
        for item in response.get("items", []):
            video_id = (item.get("id") or {}).get("videoId")
            if video_id:
                ids.append(str(video_id))
        deduped = list(dict.fromkeys(ids))
        self._search_cache[cache_key] = deduped
        return deduped

    def _load_video_details(self, video_ids: list[str]) -> None:
        missing = [video_id for video_id in video_ids if video_id not in self._video_cache]
        if not missing:
            return
        for i in range(0, len(missing), 50):
            chunk = missing[i : i + 50]
            try:
                response = (
                    self._youtube.videos()
                    .list(
                        part="snippet,statistics",
                        id=",".join(chunk),
                        maxResults=len(chunk),
                    )
                    .execute()
                )
            except Exception as exc:
                logger.warning("videos.list failed for %s ids: %s", len(chunk), exc)
                continue
            for item in response.get("items", []):
                video_id = str(item.get("id") or "")
                if video_id:
                    self._video_cache[video_id] = item

    def fetch_keyword_videos(
        self,
        keyword: str,
        max_results: int = 10,
        orders: tuple[str, ...] = DEFAULT_ORDERS,
        region_code: str = "US",
        months_back: int = 3,
    ) -> list[YouTubeVideoMetadata]:
        clean_keyword = (keyword or "").strip()
        if not clean_keyword:
            return []
        published_after = months_ago_iso(months_back)
        safe_region = (region_code or "US").strip().upper()

        ordered_ids: list[str] = []
        source_order_map: dict[str, str] = {}

        for order in orders:
            try:
                ids = self._search_video_ids(
                    clean_keyword,
                    order,
                    max_results=max_results,
                    region_code=safe_region,
                    published_after=published_after,
                )
            except Exception as exc:
                logger.warning("search.list failed for keyword=%s order=%s: %s", clean_keyword, order, exc)
                continue
            for video_id in ids:
                if video_id not in source_order_map:
                    source_order_map[video_id] = order
                ordered_ids.append(video_id)

        deduped_ids = list(dict.fromkeys(ordered_ids))
        self._load_video_details(deduped_ids)

        videos: list[YouTubeVideoMetadata] = []
        for video_id in deduped_ids:
            item = self._video_cache.get(video_id, {})
            snippet = item.get("snippet") or {}
            statistics = item.get("statistics") or {}
            published_at = str(snippet.get("publishedAt") or "")
            views = int(statistics.get("viewCount") or 0)
            days = days_since_publish(published_at)
            vpd = views / max(1, days)
            if days > (max(1, min(3, int(months_back))) * 31):
                continue
            videos.append(
                YouTubeVideoMetadata(
                    video_id=video_id,
                    keyword=clean_keyword,
                    title=str(snippet.get("title") or ""),
                    channel_title=str(snippet.get("channelTitle") or ""),
                    published_at=published_at,
                    views=views,
                    days_since_publish=days,
                    views_per_day=round(vpd, 4),
                    source_order=source_order_map.get(video_id, "relevance"),
                    url=f"https://www.youtube.com/watch?v={video_id}",
                )
            )
        return videos

    def analyze_keywords(
        self,
        keywords: list[str],
        max_results: int = 10,
        orders: tuple[str, ...] = DEFAULT_ORDERS,
        region_code: str = "US",
        months_back: int = 3,
    ) -> list[KeywordAnalysis]:
        return [
            KeywordAnalysis(
                keyword=keyword,
                videos=self.fetch_keyword_videos(
                    keyword,
                    max_results=max_results,
                    orders=orders,
                    region_code=region_code,
                    months_back=months_back,
                ),
            )
            for keyword in keywords
        ]
