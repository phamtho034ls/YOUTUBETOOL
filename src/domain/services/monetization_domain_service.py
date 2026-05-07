from __future__ import annotations


def monetization_signals(*, keywords: list[str], avg_views_per_day: float, lifecycle_stage: str) -> dict[str, float]:
    text = " ".join(keywords).lower()
    affiliate_tokens = ("best", "review", "vs", "comparison", "buy", "top", "under $")
    sponsor_tokens = ("setup", "routine", "challenge", "transformation", "series")
    evergreen_tokens = ("guide", "tutorial", "for beginners", "how to", "explained")

    affiliate_hits = sum(1 for token in affiliate_tokens if token in text)
    sponsor_hits = sum(1 for token in sponsor_tokens if token in text)
    evergreen_hits = sum(1 for token in evergreen_tokens if token in text)

    affiliate_potential = min(1.0, 0.2 + (0.15 * affiliate_hits))
    sponsorship_potential = min(1.0, 0.15 + (0.14 * sponsor_hits))
    cpm_estimation = min(1.0, (avg_views_per_day / 5000.0))
    evergreen_score = min(1.0, 0.2 + (0.16 * evergreen_hits))
    if lifecycle_stage in {"declining", "saturated"}:
        evergreen_score = max(0.0, evergreen_score - 0.15)
    return {
        "affiliate_potential": affiliate_potential,
        "sponsorship_potential": sponsorship_potential,
        "cpm_estimation": cpm_estimation,
        "evergreen_score": evergreen_score,
    }
