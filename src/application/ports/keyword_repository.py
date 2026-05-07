from __future__ import annotations

from typing import Any, Protocol

from src.application.dto.responses import KeywordScoreDTO


class KeywordRepository(Protocol):
    def upsert_keyword_metrics(
        self,
        *,
        topic: str,
        item: KeywordScoreDTO,
        country_code: str = "US",
        status: str = "pending",
    ) -> int: ...

    def list_keywords_for_niche(self, niche_id: int) -> list[dict[str, Any]]: ...

    def list_topics(self) -> list[str]: ...
