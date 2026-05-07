from __future__ import annotations

from typing import Protocol


class DiscoveryRunRepository(Protocol):
    def create_run(
        self,
        *,
        topic: str,
        country_code: str,
        country_name: str,
        months_back: int,
        min_keywords: int,
        max_keywords: int,
        max_results_per_order: int,
    ) -> int: ...

    def complete_run(
        self,
        run_id: int,
        *,
        keywords_discovered: int,
        videos_indexed: int,
        niches_discovered: int,
        gold_candidates: int,
        status: str = "completed",
        error_message: str | None = None,
    ) -> None: ...
