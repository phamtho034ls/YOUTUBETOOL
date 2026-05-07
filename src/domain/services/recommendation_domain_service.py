from __future__ import annotations


def recommendation_scores(
    *,
    authority_concentration: float,
    channel_dominance: float,
    small_creator_opportunity: float,
    trend_persistence: float,
    evergreen_score: float,
    lifecycle_stage: str,
    saturation_index: float,
    intent_diversity: float,
    cluster_size_signal: float,
) -> dict[str, float]:
    lifecycle_health_map = {
        "emerging": 0.8,
        "growing": 0.95,
        "stable": 0.85,
        "saturated": 0.45,
        "declining": 0.2,
    }
    lifecycle_health = lifecycle_health_map.get(lifecycle_stage, 0.7)
    entry_ease = (0.4 * (1.0 - authority_concentration)) + (0.3 * small_creator_opportunity) + (0.3 * (1.0 - channel_dominance))
    long_term = (0.35 * trend_persistence) + (0.25 * evergreen_score) + (0.2 * lifecycle_health) + (0.2 * (1.0 - saturation_index))
    scalability = (0.4 * intent_diversity) + (0.3 * cluster_size_signal) + (0.3 * trend_persistence)
    final_score = (0.35 * entry_ease) + (0.4 * long_term) + (0.25 * scalability)
    return {
        "ease_to_enter": max(0.0, min(1.0, entry_ease)),
        "long_term_opportunity": max(0.0, min(1.0, long_term)),
        "content_scalability": max(0.0, min(1.0, scalability)),
        "final_score": max(0.0, min(1.0, final_score)),
    }
