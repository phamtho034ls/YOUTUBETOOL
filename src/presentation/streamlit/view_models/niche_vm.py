from __future__ import annotations

from collections import defaultdict
from typing import Any


def _normalize(values: list[float]) -> list[float]:
    if not values:
        return []
    mn = min(values)
    mx = max(values)
    if mx == mn:
        return [1.0 for _ in values]
    return [(v - mn) / (mx - mn) for v in values]


def compute_opportunity_scores(niches: list[dict[str, Any]]) -> dict[int, float]:
    raws: list[tuple[int, float]] = []
    for row in niches:
        raw = float(row.get("score", 0.0)) + float(row.get("stability_score", 0.0)) - float(
            row.get("competition_score", 0.0)
        )
        raws.append((int(row["id"]), raw))
    normalized = _normalize([item[1] for item in raws])
    return {row_id: round(norm * 10.0, 2) for (row_id, _), norm in zip(raws, normalized)}


def bucket_label(value: float, low_cut: float = 0.35, high_cut: float = 0.67) -> str:
    if value >= high_cut:
        return "High"
    if value <= low_cut:
        return "Low"
    return "Medium"


def generate_insight_label(
    *,
    stability: float,
    competition_score: float,
    competition_index: float,
    avg_views_per_day: float,
) -> str:
    if stability >= 0.67 and competition_score >= 0.67:
        return "GOLD NICHE"
    if stability >= 0.67 and 0.35 <= competition_score < 0.67:
        return "STABLE"
    if competition_index >= 0.67:
        return "HARD NICHE"
    if stability < 0.35 and avg_views_per_day >= 1000:
        return "TREND SPIKE"
    if competition_score >= 0.67:
        return "Easy Entry"
    return "Stable Income"


def label_color(label: str) -> str:
    if "GOLD" in label or "Easy Entry" in label or "STABLE" in label:
        return "#d1fae5"
    if "TREND" in label:
        return "#fef9c3"
    if "HARD" in label:
        return "#fee2e2"
    return "#f3f4f6"


def summarize_niche(niche: dict[str, Any], keywords: list[dict[str, Any]]) -> dict[str, str | float]:
    total_keywords = len(keywords)
    avg_vpd = round(
        sum(float(item.get("avg_views_per_day", 0.0)) for item in keywords) / max(1, total_keywords),
        2,
    )
    best_keyword = max(keywords, key=lambda x: float(x.get("score", 0.0)), default=None)
    best_keyword_text = str(best_keyword.get("keyword")) if best_keyword else "N/A"

    stability = float(niche.get("stability_score", 0.0))
    competition = float(niche.get("competition_score", 0.0))
    if stability >= 0.67 and competition >= 0.67:
        ai_note = (
            "This niche shows stable traffic with low competition. "
            "Ideal for consistent monetization via affiliate and repeatable content series."
        )
    elif stability >= 0.67:
        ai_note = (
            "This niche is stable, but competition requires stronger positioning. "
            "Focus on differentiated angles and keyword clusters."
        )
    elif competition < 0.35:
        ai_note = (
            "This niche is highly competitive and less stable. "
            "Avoid unless you have clear authority or unique distribution."
        )
    else:
        ai_note = (
            "This niche is moderate on stability and competition. "
            "Run a small content test before committing a full series."
        )

    return {
        "avg_views_per_day": avg_vpd,
        "stability_score": round(stability, 3),
        "competition_score": round(float(niche.get("competition_score", 0.0)), 3),
        "number_of_keywords": total_keywords,
        "best_keyword": best_keyword_text,
        "ai_explanation": ai_note,
    }


def keyword_pattern_groups(keywords: list[str]) -> list[tuple[str, int]]:
    buckets: dict[str, int] = defaultdict(int)
    for kw in keywords:
        q = kw.lower()
        if "under $" in q:
            buckets["under $X + topic"] += 1
        if "budget" in q or "cheap" in q or "low budget" in q:
            buckets["budget/cheap + topic"] += 1
        if "diy" in q:
            buckets["DIY + topic"] += 1
        if "quick" in q or "simple" in q:
            buckets["quick/simple + topic"] += 1
        if "for beginners" in q:
            buckets["beginner intent + topic"] += 1
    if not buckets:
        buckets["general long-tail patterns"] = len(keywords)
    return sorted(buckets.items(), key=lambda x: x[1], reverse=True)


def is_small_niche(keywords: list[dict[str, Any]], threshold: float) -> bool:
    avg_vpd = sum(float(row.get("avg_views_per_day", 0.0)) for row in keywords) / max(1, len(keywords))
    return avg_vpd < threshold
