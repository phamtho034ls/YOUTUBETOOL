from __future__ import annotations

from collections import Counter, defaultdict

from src.application.dto.responses import VideoDTO


def competition_intelligence(videos: list[VideoDTO]) -> dict[str, float]:
    if not videos:
        return {
            "channel_dominance": 0.0,
            "upload_frequency": 0.0,
            "authority_concentration": 0.0,
            "small_creator_opportunity": 0.5,
        }

    channel_views: defaultdict[str, float] = defaultdict(float)
    channel_count: Counter[str] = Counter()
    total_views = 0.0
    small_creator_hits = 0
    for video in videos:
        channel = (video.channel_title or "").strip().lower() or "unknown"
        views = max(0.0, float(video.views))
        total_views += views
        channel_views[channel] += views
        channel_count[channel] += 1
        if views < 150_000:
            small_creator_hits += 1

    if total_views <= 0:
        total_views = 1.0
    shares = sorted((value / total_views for value in channel_views.values()), reverse=True)
    channel_dominance = shares[0] if shares else 0.0
    authority_concentration = sum(share * share for share in shares)  # HHI-like
    upload_frequency = min(1.0, (sum(channel_count.values()) / max(1, len(channel_count))) / 8.0)
    small_creator_opportunity = min(1.0, small_creator_hits / max(1, len(videos)))
    return {
        "channel_dominance": channel_dominance,
        "upload_frequency": upload_frequency,
        "authority_concentration": authority_concentration,
        "small_creator_opportunity": small_creator_opportunity,
    }
