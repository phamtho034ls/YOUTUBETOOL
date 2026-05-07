from __future__ import annotations

from autokey.miner import mine_keywords
from src.infrastructure.errors import ExternalApiError


class KeywordMinerOpenAIGateway:
    def mine_keywords(
        self,
        topic: str,
        *,
        country_name: str,
        min_count: int,
        max_count: int,
    ) -> list[str]:
        try:
            return mine_keywords(
                topic,
                country_name=country_name,
                min_count=min_count,
                max_count=max_count,
            )
        except Exception as exc:
            raise ExternalApiError(str(exc)) from exc
