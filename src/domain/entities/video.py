from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Video:
    video_id: str
    keyword: str
    title: str
    channel_title: str
    published_at: str
    views: int
    days_since_publish: int
    views_per_day: float
    source_order: str
    url: str
