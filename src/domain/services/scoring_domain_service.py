from __future__ import annotations


def is_gold_niche(*, score: float, stability_index: float, competition_index: float) -> bool:
    return score >= 0.62 and stability_index >= 0.60 and competition_index <= 0.45
