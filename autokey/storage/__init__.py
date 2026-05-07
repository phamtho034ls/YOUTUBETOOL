"""Persistence helpers for niche discovery metadata."""

from autokey.storage.db import (
    clear_niches_for_topic,
    init_database,
    list_keywords,
    list_keywords_for_niche,
    list_niches,
    list_topics,
    list_videos_for_keyword,
    map_keywords_to_niche,
    set_video_selected,
    update_niche_status,
    upsert_keyword,
    upsert_keyword_metrics,
    upsert_niche,
    upsert_video_rows,
)

__all__ = [
    "clear_niches_for_topic",
    "init_database",
    "list_keywords",
    "list_keywords_for_niche",
    "list_niches",
    "list_topics",
    "list_videos_for_keyword",
    "map_keywords_to_niche",
    "set_video_selected",
    "update_niche_status",
    "upsert_keyword",
    "upsert_keyword_metrics",
    "upsert_niche",
    "upsert_video_rows",
]
