from __future__ import annotations

from typing import Protocol


class KeywordMinerGateway(Protocol):
    def mine_keywords(
        self,
        topic: str,
        *,
        country_name: str,
        min_count: int,
        max_count: int,
    ) -> list[str]: ...
