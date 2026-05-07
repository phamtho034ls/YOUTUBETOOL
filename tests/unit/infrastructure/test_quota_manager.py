from __future__ import annotations

import pytest

from src.infrastructure.clients.youtube_quota_manager import YouTubeQuotaManager
from src.infrastructure.errors import QuotaExceededError


def test_quota_manager_consume_and_snapshot() -> None:
    manager = YouTubeQuotaManager(daily_budget=100, warning_ratio=0.8)
    manager.consume(25, reason="test")
    snapshot = manager.snapshot()
    assert snapshot.consumed == 25
    assert snapshot.remaining == 75
    assert 0.0 < snapshot.utilization_ratio < 1.0


def test_quota_manager_raises_when_budget_exceeded() -> None:
    manager = YouTubeQuotaManager(daily_budget=10, warning_ratio=0.8)
    manager.consume(8, reason="test")
    with pytest.raises(QuotaExceededError):
        manager.consume(5, reason="overflow")
