from __future__ import annotations

from typing import Any

from src.application.dto.recommendation_dto import (
    RecommendationBreakdownDTO,
    RecommendationBundleDTO,
    RecommendationItemDTO,
)
from src.application.ports.recommendation_data_repository import RecommendationDataRepository
from src.domain.services.recommendation_engine_domain import (
    confidence_score,
    entry_difficulty_label,
    entry_ease,
    final_score,
    opportunity_score,
    risk_score,
)


class RecommendationEngineService:
    def __init__(self, repository: RecommendationDataRepository, *, profile: str = "balanced") -> None:
        self._repository = repository
        self._profile = profile

    def build_recommendations(self, *, topic: str | None, country_code: str | None) -> RecommendationBundleDTO:
        niches = self._repository.list_niche_feature_rows(topic=topic, country_code=country_code)
        keywords = self._repository.list_keyword_feature_rows(topic=topic, country_code=country_code)
        markets = self._repository.list_market_feature_rows(topic=topic)

        niche_ranked = self._rank_items(niches, label_key="name", id_prefix="niche")
        keyword_ranked = self._rank_items(keywords, label_key="keyword", id_prefix="keyword")
        opportunity_ranked = [item for item in niche_ranked if item.breakdown.risk_score <= 0.55]
        market_ranked = self._rank_items(markets, label_key="market", id_prefix="market")

        easiest_markets = sorted(market_ranked, key=lambda row: row.breakdown.entry_ease, reverse=True)[:10]
        return RecommendationBundleDTO(
            best_niches=niche_ranked[:10],
            best_keywords=keyword_ranked[:15],
            best_opportunities=opportunity_ranked[:10],
            easiest_markets=easiest_markets,
        )

    def _rank_items(self, rows: list[dict[str, Any]], *, label_key: str, id_prefix: str) -> list[RecommendationItemDTO]:
        ranked: list[RecommendationItemDTO] = []
        for idx, row in enumerate(rows):
            authority_concentration = float(row.get("authority_concentration", 0.0))
            channel_dominance = float(row.get("channel_dominance", 0.0))
            small_creator_opportunity = float(row.get("small_creator_opportunity", 0.5))
            saturation_risk = float(row.get("saturation_risk", 0.0))
            trend_persistence = float(row.get("trend_persistence", row.get("long_term_opportunity", 0.0)))
            monetization_potential = float(row.get("monetization_potential", row.get("long_term_opportunity", 0.0)))
            content_scalability = float(row.get("content_scalability", 0.0))
            long_term_opportunity_v = float(row.get("long_term_opportunity", 0.0))
            channel_growth_potential = float(
                row.get(
                    "channel_growth_potential",
                    (0.3 * small_creator_opportunity) + (0.3 * trend_persistence) + (0.4 * content_scalability),
                )
            )
            competition_volatility = float(row.get("competition_volatility", min(1.0, authority_concentration + channel_dominance)))
            lifecycle_stage = str(row.get("lifecycle_stage", "stable")).lower()
            lifecycle_decline_risk = 1.0 if lifecycle_stage == "declining" else (0.7 if lifecycle_stage == "saturated" else 0.2)
            trend_instability = max(0.0, 1.0 - trend_persistence)

            entry = entry_ease(
                authority_concentration=authority_concentration,
                channel_dominance=channel_dominance,
                small_creator_opportunity=small_creator_opportunity,
                saturation_risk=saturation_risk,
            )
            opportunity = opportunity_score(
                long_term_opportunity=long_term_opportunity_v,
                trend_persistence=trend_persistence,
                monetization_potential=monetization_potential,
                content_scalability=content_scalability,
                channel_growth_potential=channel_growth_potential,
            )
            risk = risk_score(
                saturation_risk=saturation_risk,
                competition_volatility=competition_volatility,
                lifecycle_decline_risk=lifecycle_decline_risk,
                trend_instability=trend_instability,
            )
            final = final_score(opportunity=opportunity, entry=entry, risk=risk, profile=self._profile)

            completeness = float(row.get("data_completeness", 0.85))
            consistency = max(0.0, 1.0 - abs(opportunity - entry))
            sample_size = float(row.get("sample_size_score", 0.75))
            confidence = confidence_score(
                data_completeness=completeness,
                signal_consistency=consistency,
                sample_size_score=sample_size,
            )
            effort = min(1.0, (0.45 * competition_volatility) + (0.35 * (1.0 - content_scalability)) + (0.20 * saturation_risk))
            reason = self._build_reason(
                label=str(row.get(label_key, "-")),
                opportunity=opportunity,
                entry=entry,
                risk=risk,
                lifecycle_stage=lifecycle_stage,
            )
            ranked.append(
                RecommendationItemDTO(
                    id=f"{id_prefix}-{idx}",
                    label=str(row.get(label_key, "-")),
                    recommendation_reason=reason,
                    confidence_score=confidence,
                    entry_difficulty=entry_difficulty_label(entry),
                    saturation_risk=saturation_risk,
                    monetization_potential=monetization_potential,
                    estimated_effort=effort,
                    breakdown=RecommendationBreakdownDTO(
                        opportunity_score=opportunity,
                        entry_ease=entry,
                        risk_score=risk,
                        final_score=final,
                    ),
                )
            )
        return sorted(ranked, key=lambda item: item.breakdown.final_score, reverse=True)

    @staticmethod
    def _build_reason(*, label: str, opportunity: float, entry: float, risk: float, lifecycle_stage: str) -> str:
        positives: list[str] = []
        if opportunity >= 0.7:
            positives.append("strong long-term upside")
        if entry >= 0.65:
            positives.append("low-to-moderate entry barriers")
        if lifecycle_stage in {"emerging", "growing", "stable"}:
            positives.append(f"{lifecycle_stage} lifecycle momentum")
        if not positives:
            positives.append("balanced opportunity signals")
        risk_line = "risk remains controlled" if risk <= 0.45 else "risk needs close monitoring"
        return f"{label} is recommended due to {', '.join(positives)}; {risk_line}."
