from __future__ import annotations

import statistics


def trend_persistence_score(history: list[float], current: float) -> float:
    series = [*history, current]
    if not series:
        return 0.0
    mean_v = max(1.0, statistics.fmean(series))
    volatility = statistics.pstdev(series) if len(series) > 1 else 0.0
    return max(0.0, min(1.0, 1.0 - (volatility / (mean_v + 1.0))))


def detect_lifecycle_stage(history: list[float], current: float) -> str:
    if not history:
        return "emerging"
    recent_mean = statistics.fmean(history[-3:]) if len(history) >= 3 else statistics.fmean(history)
    baseline = max(1.0, statistics.fmean(history))
    growth_ratio = (current - recent_mean) / baseline
    if growth_ratio >= 0.35:
        return "growing"
    if growth_ratio >= 0.1:
        return "stable"
    if growth_ratio <= -0.3:
        return "declining"
    if len(history) >= 6 and statistics.pstdev(history[-6:]) < (0.08 * baseline):
        return "saturated"
    return "stable"
