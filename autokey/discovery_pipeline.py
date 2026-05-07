"""
Compatibility wrapper for legacy discovery imports.
"""

from __future__ import annotations

from autokey.niche_discovery_pipeline import NicheDiscoveryResult, run_niche_discovery

DiscoveryResult = NicheDiscoveryResult


def run_discovery(
    topic: str,
    *,
    min_keywords: int = 100,
    max_keywords: int = 300,
    max_videos_per_keyword: int = 6,
) -> NicheDiscoveryResult:
    return run_niche_discovery(
        topic=topic,
        min_keywords=min_keywords,
        max_keywords=max_keywords,
        max_results_per_order=max_videos_per_keyword,
    )
