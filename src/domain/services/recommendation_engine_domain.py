from __future__ import annotations


def _clip(value: float) -> float:
    return max(0.0, min(1.0, value))


def entry_ease(
    *,
    authority_concentration: float,
    channel_dominance: float,
    small_creator_opportunity: float,
    saturation_risk: float,
) -> float:
    score = (
        (0.40 * (1.0 - authority_concentration))
        + (0.30 * (1.0 - channel_dominance))
        + (0.20 * small_creator_opportunity)
        + (0.10 * (1.0 - saturation_risk))
    )
    return _clip(score)


def opportunity_score(
    *,
    long_term_opportunity: float,
    trend_persistence: float,
    monetization_potential: float,
    content_scalability: float,
    channel_growth_potential: float,
) -> float:
    score = (
        (0.30 * long_term_opportunity)
        + (0.25 * trend_persistence)
        + (0.20 * monetization_potential)
        + (0.15 * content_scalability)
        + (0.10 * channel_growth_potential)
    )
    return _clip(score)


def risk_score(
    *,
    saturation_risk: float,
    competition_volatility: float,
    lifecycle_decline_risk: float,
    trend_instability: float,
) -> float:
    score = (
        (0.35 * saturation_risk)
        + (0.30 * competition_volatility)
        + (0.20 * lifecycle_decline_risk)
        + (0.15 * trend_instability)
    )
    return _clip(score)


def final_score(*, opportunity: float, entry: float, risk: float, profile: str) -> float:
    profile_name = (profile or "balanced").strip().lower()
    if profile_name == "conservative":
        score = (0.35 * opportunity) + (0.35 * entry) - (0.30 * risk)
    elif profile_name == "aggressive":
        score = (0.48 * opportunity) + (0.32 * entry) - (0.20 * risk)
    else:
        score = (0.40 * opportunity) + (0.35 * entry) - (0.25 * risk)
    return _clip(score)


def confidence_score(*, data_completeness: float, signal_consistency: float, sample_size_score: float) -> float:
    score = (0.40 * data_completeness) + (0.35 * signal_consistency) + (0.25 * sample_size_score)
    return _clip(score)


def entry_difficulty_label(entry: float) -> str:
    if entry >= 0.67:
        return "Easy"
    if entry >= 0.40:
        return "Medium"
    return "Hard"
