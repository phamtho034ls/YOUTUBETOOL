from __future__ import annotations

from typing import Any, Protocol


class RecommendationDataRepository(Protocol):
    def list_niche_feature_rows(self, *, topic: str | None, country_code: str | None) -> list[dict[str, Any]]: ...

    def list_keyword_feature_rows(self, *, topic: str | None, country_code: str | None) -> list[dict[str, Any]]: ...

    def list_market_feature_rows(self, *, topic: str | None) -> list[dict[str, Any]]: ...
