from __future__ import annotations

INTENT_LABELS = (
    "beginner",
    "budget",
    "educational",
    "entertainment",
    "comparison",
    "tutorial",
    "review",
    "problem-solving",
)

_INTENT_RULES: dict[str, tuple[str, ...]] = {
    "beginner": ("beginner", "for starters", "first time", "nhap mon"),
    "budget": ("budget", "cheap", "under $", "gia re", "value"),
    "educational": ("learn", "explained", "education", "co ban", "how it works"),
    "entertainment": ("funny", "viral", "best moments", "reaction", "entertainment"),
    "comparison": ("vs", "compare", "comparison", "which is better"),
    "tutorial": ("how to", "tutorial", "guide", "step by step", "setup"),
    "review": ("review", "hands on", "pros and cons", "rating"),
    "problem-solving": ("fix", "problem", "issue", "khac phuc", "troubleshoot"),
}


def classify_intents(text: str) -> dict[str, float]:
    value = (text or "").lower()
    if not value:
        return {"educational": 0.5}

    scores: dict[str, float] = {}
    for intent, patterns in _INTENT_RULES.items():
        hit_count = sum(1 for pattern in patterns if pattern in value)
        if hit_count:
            scores[intent] = min(1.0, 0.45 + (0.2 * hit_count))
    if not scores:
        return {"educational": 0.4, "problem-solving": 0.3}
    return scores
