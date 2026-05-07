from __future__ import annotations

from pydantic import BaseModel, Field


class VideoDTO(BaseModel):
    video_id: str
    keyword: str
    title: str
    channel_title: str
    published_at: str
    views: int = Field(default=0, ge=0)
    days_since_publish: int = Field(default=1, ge=1)
    views_per_day: float = Field(default=0.0, ge=0.0)
    source_order: str = "relevance"
    url: str


class KeywordScoreDTO(BaseModel):
    keyword: str
    score: float
    stability_score: float
    stability_index: float
    competition_score: float
    competition_index: float
    avg_views_per_day: float
    views_median: float
    views_std_dev: float


class ClusterDTO(BaseModel):
    niche_name: str
    keywords: list[str]


class NicheDTO(BaseModel):
    niche_name: str
    keywords: list[str]
    score: float
    stability_index: float
    competition_score: float
    competition_index: float
    is_gold_candidate: bool


class NicheDiscoveryResponseDTO(BaseModel):
    topic: str
    country_code: str
    country_name: str
    months_back: int
    keywords_discovered: int
    videos_indexed: int
    niches_discovered: int
    gold_candidates: int
