from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Niche:
    name: str
    topic: str
    score: float
    stability_score: float
    competition_score: float
    competition_index: float
    is_gold_candidate: bool
    number_of_keywords: int
