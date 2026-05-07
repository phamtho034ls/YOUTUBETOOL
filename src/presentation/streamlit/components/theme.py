from __future__ import annotations

LIFECYCLE_COLORS = {
    "emerging": "#3b82f6",
    "growing": "#14b8a6",
    "stable": "#22c55e",
    "saturated": "#f59e0b",
    "declining": "#ef4444",
    "unknown": "#6b7280",
}


def lifecycle_color(stage: str) -> str:
    return LIFECYCLE_COLORS.get((stage or "unknown").strip().lower(), LIFECYCLE_COLORS["unknown"])


def risk_color(competition_index: float) -> str:
    value = float(competition_index)
    if value <= 0.35:
        return "#22c55e"
    if value <= 0.65:
        return "#f59e0b"
    return "#ef4444"
