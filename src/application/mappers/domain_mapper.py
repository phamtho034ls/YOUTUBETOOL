from __future__ import annotations

from src.application.dto.responses import KeywordScoreDTO, NicheDTO, VideoDTO
from src.domain.entities.niche import Niche
from src.domain.entities.video import Video


def video_to_dto(video: Video) -> VideoDTO:
    return VideoDTO(
        video_id=video.video_id,
        keyword=video.keyword,
        title=video.title,
        channel_title=video.channel_title,
        published_at=video.published_at,
        views=video.views,
        days_since_publish=video.days_since_publish,
        views_per_day=video.views_per_day,
        source_order=video.source_order,
        url=video.url,
    )


def niche_to_dto(niche: Niche, keywords: list[str]) -> NicheDTO:
    return NicheDTO(
        niche_name=niche.name,
        keywords=keywords,
        score=niche.score,
        stability_index=niche.stability_score,
        competition_score=niche.competition_score,
        competition_index=niche.competition_index,
        is_gold_candidate=niche.is_gold_candidate,
    )


def keyword_score_dict_to_dto(keyword: str, score: object) -> KeywordScoreDTO:
    return KeywordScoreDTO(
        keyword=keyword,
        score=float(getattr(score, "score", 0.0)),
        stability_score=float(getattr(score, "stability_score", 0.0)),
        stability_index=float(getattr(score, "stability_index", 0.0)),
        competition_score=float(getattr(score, "competition_score", 0.0)),
        competition_index=float(getattr(score, "competition_index", 0.0)),
        avg_views_per_day=float(getattr(score, "avg_views_per_day", 0.0)),
        views_median=float(getattr(score, "views_median", 0.0)),
        views_std_dev=float(getattr(score, "views_std_dev", 0.0)),
    )
