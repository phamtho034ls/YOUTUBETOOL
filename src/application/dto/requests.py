from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class NicheDiscoveryRequestDTO(BaseModel):
    topic: str = Field(min_length=1)
    country_code: str = Field(default="US", min_length=2, max_length=2)
    country_name: str = Field(default="United States", min_length=2)
    months_back: int = Field(default=3, ge=1, le=3)
    min_keywords: int = Field(default=100, ge=1)
    max_keywords: int = Field(default=300, ge=1)
    max_results_per_order: int = Field(default=6, ge=1, le=50)
    orders: tuple[str, ...] = ("viewCount", "date", "relevance")

    @field_validator("topic", "country_name")
    @classmethod
    def _strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be empty")
        return cleaned

    @field_validator("country_code")
    @classmethod
    def _normalize_country_code(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("max_keywords")
    @classmethod
    def _validate_keyword_range(cls, value: int, info) -> int:
        min_keywords = int(info.data.get("min_keywords", 1))
        if value < min_keywords:
            raise ValueError("max_keywords must be >= min_keywords")
        return value


class ListNichesRequestDTO(BaseModel):
    topic: str | None = None
    country_code: str | None = None
    lifecycle_stage: str | None = None
    intents: list[str] = []
    min_ease_to_enter: float = 0.0
    min_score: float = 0.0
    min_stability: float = 0.0
    max_competition: float = 1.0
    order_by: str = "score"
