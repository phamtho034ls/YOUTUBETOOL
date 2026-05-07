from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import logging

from src.infrastructure.errors import QuotaExceededError
from src.infrastructure.observability.metrics import YOUTUBE_QUOTA_CONSUMED

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class QuotaSnapshot:
    consumed: int
    budget: int
    remaining: int
    utilization_ratio: float


class YouTubeQuotaManager:
    def __init__(self, *, daily_budget: int, warning_ratio: float = 0.85) -> None:
        self._daily_budget = max(1, daily_budget)
        self._warning_ratio = min(0.99, max(0.1, warning_ratio))
        self._date = date.today()
        self._consumed = 0

    def consume(self, units: int, reason: str) -> None:
        self._reset_if_new_day()
        units = max(0, units)
        projected = self._consumed + units
        if projected > self._daily_budget:
            raise QuotaExceededError(
                f"YouTube quota exceeded. requested={units}, consumed={self._consumed}, budget={self._daily_budget}"
            )
        self._consumed = projected
        YOUTUBE_QUOTA_CONSUMED.inc(units)
        if self._consumed / self._daily_budget >= self._warning_ratio:
            logger.warning(
                "YouTube quota approaching daily budget",
                extra={
                    "quota_consumed": self._consumed,
                    "quota_budget": self._daily_budget,
                    "reason": reason,
                },
            )

    def snapshot(self) -> QuotaSnapshot:
        self._reset_if_new_day()
        remaining = max(0, self._daily_budget - self._consumed)
        return QuotaSnapshot(
            consumed=self._consumed,
            budget=self._daily_budget,
            remaining=remaining,
            utilization_ratio=self._consumed / self._daily_budget,
        )

    def _reset_if_new_day(self) -> None:
        today = date.today()
        if self._date != today:
            self._date = today
            self._consumed = 0
