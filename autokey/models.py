"""
Shared data models for niche discovery persistence.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class KeywordRecord(BaseModel):
    id: int
    keyword: str
    topic: str
    score: float = Field(default=0.0)
    stability_score: float = Field(default=0.0)
    competition_score: float = Field(default=0.0)
    competition_index: float = Field(default=1.0)
    avg_views_per_day: float = Field(default=0.0)
    views_median: float = Field(default=0.0)
    views_std_dev: float = Field(default=0.0)
    status: str = Field(default="pending")


class NicheRecord(BaseModel):
    id: int
    name: str
    topic: str
    score: float = Field(default=0.0)
    stability_score: float = Field(default=0.0)
    competition_score: float = Field(default=0.0)
    competition_index: float = Field(default=1.0)
    gold_candidate: bool = Field(default=False)
    number_of_keywords: int = Field(default=0)
    status: str = Field(default="pending")


class VideoRecord(BaseModel):
    id: int
    keyword_id: int
    video_id: str
    title: str
    channel_title: str
    url: str
    views: int = Field(default=0)
    published_at: str
    days_since_publish: int = Field(default=365)
    views_per_day: float = Field(default=0.0)
    selected: bool = Field(default=False)
