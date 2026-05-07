from __future__ import annotations

from pydantic import BaseModel, Field


class RecommendationBreakdownDTO(BaseModel):
    opportunity_score: float = Field(ge=0.0, le=1.0)
    entry_ease: float = Field(ge=0.0, le=1.0)
    risk_score: float = Field(ge=0.0, le=1.0)
    final_score: float = Field(ge=0.0, le=1.0)


class RecommendationItemDTO(BaseModel):
    id: str
    label: str
    recommendation_reason: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    entry_difficulty: str
    saturation_risk: float = Field(ge=0.0, le=1.0)
    monetization_potential: float = Field(ge=0.0, le=1.0)
    estimated_effort: float = Field(ge=0.0, le=1.0)
    breakdown: RecommendationBreakdownDTO


class RecommendationBundleDTO(BaseModel):
    best_niches: list[RecommendationItemDTO]
    best_keywords: list[RecommendationItemDTO]
    best_opportunities: list[RecommendationItemDTO]
    easiest_markets: list[RecommendationItemDTO]
