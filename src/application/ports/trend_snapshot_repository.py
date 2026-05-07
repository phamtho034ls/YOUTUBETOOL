from __future__ import annotations

from datetime import date
from typing import Protocol


class TrendSnapshotRepository(Protocol):
    def create_keyword_snapshot(
        self,
        *,
        keyword_id: int,
        topic: str,
        country_code: str,
        snapshot_date: date,
        score: float,
        avg_views_per_day: float,
        stability_index: float,
        competition_index: float,
        run_id: int | None = None,
    ) -> int: ...
