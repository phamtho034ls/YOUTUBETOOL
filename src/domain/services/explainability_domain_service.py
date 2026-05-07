from __future__ import annotations


def build_explanation(
    *,
    final_score: float,
    ease_to_enter: float,
    long_term_opportunity: float,
    content_scalability: float,
    channel_dominance: float,
    authority_concentration: float,
    lifecycle_stage: str,
) -> dict[str, str]:
    positives: list[str] = []
    if ease_to_enter >= 0.65:
        positives.append("entry barriers are manageable for smaller creators")
    if long_term_opportunity >= 0.65:
        positives.append("trend persistence indicates repeatable audience demand")
    if content_scalability >= 0.65:
        positives.append("content angles are scalable across multiple intents")
    if lifecycle_stage in {"emerging", "growing", "stable"}:
        positives.append(f"lifecycle stage is {lifecycle_stage}, still healthy for expansion")
    if not positives:
        positives.append("balanced signals across competition, trend, and monetization")

    if channel_dominance >= 0.65 or authority_concentration >= 0.45:
        competition_reason = "competition is high due to concentrated views among dominant channels"
    elif channel_dominance <= 0.35 and authority_concentration <= 0.25:
        competition_reason = "competition is fragmented and friendly to smaller channels"
    else:
        competition_reason = "competition is moderate with room for differentiated content"

    if final_score >= 0.7:
        opportunities = "prioritize tutorial + review clusters, publish a repeatable 6-episode series"
    elif final_score >= 0.5:
        opportunities = "start with a focused micro-niche test and iterate based on retention"
    else:
        opportunities = "enter only with a unique format or authority advantage"

    return {
        "why_high": "; ".join(positives),
        "competition_reason": competition_reason,
        "opportunities": opportunities,
    }
