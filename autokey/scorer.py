"""
Stability-focused scoring for keywords and niches.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass
from typing import Protocol


class VideoLike(Protocol):
    views: int
    views_per_day: float


def _min_max_normalize(values: list[float]) -> list[float]:
    if not values:
        return []
    min_v = min(values)
    max_v = max(values)
    if math.isclose(min_v, max_v):
        return [1.0 for _ in values]
    return [(v - min_v) / (max_v - min_v) for v in values]


@dataclass
class KeywordScore:
    keyword: str
    score: float
    stability_score: float
    stability_index: float
    competition: int
    competition_index: float
    competition_score: float
    avg_views_per_day: float
    views_median: float
    views_std_dev: float


@dataclass
class NicheScore:
    niche_name: str
    keywords: list[str]
    score: float
    stability_index: float
    competition_index: float
    competition_score: float
    is_gold_candidate: bool


def score_keywords(keyword_videos: dict[str, list[VideoLike]]) -> dict[str, KeywordScore]:
    rows: list[dict[str, float | int | str]] = []

    for keyword, videos in keyword_videos.items():
        views = [max(0, int(video.views)) for video in videos]
        competition = max(1, len(videos))
        views_median = float(statistics.median(views)) if views else 0.0
        views_std_dev = float(statistics.pstdev(views)) if len(views) > 1 else 0.0
        avg_vpd = float(sum(video.views_per_day for video in videos) / competition) if videos else 0.0
        stability_raw = views_median / (views_std_dev + 1.0)
        rows.append(
            {
                "keyword": keyword,
                "competition": competition,
                "views_median": views_median,
                "views_std_dev": views_std_dev,
                "avg_views_per_day": avg_vpd,
                "stability_raw": stability_raw,
            }
        )

    stability_indices = _min_max_normalize([float(row["stability_raw"]) for row in rows])
    competition_indices = _min_max_normalize([float(row["competition"]) for row in rows])  # higher = harder
    vpd_indices = _min_max_normalize([float(row["avg_views_per_day"]) for row in rows])

    out: dict[str, KeywordScore] = {}
    for idx, row in enumerate(rows):
        stability_index = stability_indices[idx] if stability_indices else 0.0
        competition_index = competition_indices[idx] if competition_indices else 1.0
        competition_score = 1.0 - competition_index
        vpd_index = vpd_indices[idx] if vpd_indices else 0.0

        # Stability-first scoring rule, normalized to 0..1.
        keyword_score = (stability_index * 0.5) + (competition_score * 0.3) + (vpd_index * 0.2)
        keyword_score = max(0.0, min(1.0, keyword_score))

        keyword = str(row["keyword"])
        out[keyword] = KeywordScore(
            keyword=keyword,
            score=round(keyword_score, 6),
            stability_score=round(float(row["stability_raw"]), 6),
            stability_index=round(stability_index, 6),
            competition=int(row["competition"]),
            competition_index=round(competition_index, 6),
            competition_score=round(competition_score, 6),
            avg_views_per_day=round(float(row["avg_views_per_day"]), 6),
            views_median=round(float(row["views_median"]), 6),
            views_std_dev=round(float(row["views_std_dev"]), 6),
        )
    return out


def _is_gold_niche(score: float, stability_index: float, competition_index: float) -> bool:
    return score >= 0.62 and stability_index >= 0.60 and competition_index <= 0.45


def score_niches(
    clusters: list[dict[str, object]],
    keyword_scores: dict[str, KeywordScore],
) -> list[NicheScore]:
    if not clusters:
        return []

    base_scores: list[float] = []
    assembled: list[dict[str, object]] = []

    for cluster in clusters:
        niche_name = str(cluster.get("niche_name") or "Untitled Niche")
        keywords = [str(kw) for kw in (cluster.get("keywords") or []) if kw in keyword_scores]
        if not keywords:
            continue

        keyword_items = [keyword_scores[kw] for kw in keywords]
        avg_keyword_score = sum(item.score for item in keyword_items) / len(keyword_items)
        base = avg_keyword_score * math.log(len(keywords) + 1.0)
        stability_index = sum(item.stability_index for item in keyword_items) / len(keyword_items)
        competition_index = sum(item.competition_index for item in keyword_items) / len(keyword_items)
        competition_score = 1.0 - competition_index

        base_scores.append(base)
        assembled.append(
            {
                "niche_name": niche_name,
                "keywords": keywords,
                "base": base,
                "stability_index": stability_index,
                "competition_index": competition_index,
                "competition_score": competition_score,
            }
        )

    normalized = _min_max_normalize(base_scores)
    output: list[NicheScore] = []
    for idx, row in enumerate(assembled):
        score = normalized[idx] if normalized else 0.0
        output.append(
            NicheScore(
                niche_name=str(row["niche_name"]),
                keywords=list(row["keywords"]),
                score=round(score, 6),
                stability_index=round(float(row["stability_index"]), 6),
                competition_index=round(float(row["competition_index"]), 6),
                competition_score=round(float(row["competition_score"]), 6),
                is_gold_candidate=_is_gold_niche(
                    score=score,
                    stability_index=float(row["stability_index"]),
                    competition_index=float(row["competition_index"]),
                ),
            )
        )
    return output
