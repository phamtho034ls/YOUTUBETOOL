from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from src.application.dto.responses import KeywordScoreDTO, VideoDTO
from src.application.ports.semantic_insight_repository import SemanticInsightRepository
from src.domain.services.competition_domain_service import competition_intelligence
from src.domain.services.explainability_domain_service import build_explanation
from src.domain.services.intent_domain_service import classify_intents
from src.domain.services.lifecycle_domain_service import detect_lifecycle_stage, trend_persistence_score
from src.domain.services.monetization_domain_service import monetization_signals
from src.domain.services.recommendation_domain_service import recommendation_scores


@dataclass(slots=True)
class NicheSemanticInsight:
    lifecycle_stage: str
    ease_to_enter: float
    long_term_opportunity: float
    content_scalability: float
    final_score: float
    channel_dominance: float
    upload_frequency: float
    authority_concentration: float
    small_creator_opportunity: float
    affiliate_potential: float
    sponsorship_potential: float
    cpm_estimation: float
    evergreen_score: float
    why_high: str
    competition_reason: str
    opportunities: str


class SemanticEnrichmentService:
    def __init__(self, insight_repo: SemanticInsightRepository) -> None:
        self._insight_repo = insight_repo

    def persist_keyword_intents_and_trends(
        self,
        *,
        topic: str,
        country_code: str,
        keyword_id_map: dict[str, int],
        keyword_scores: dict[str, KeywordScoreDTO],
    ) -> dict[str, dict[str, float]]:
        intent_distributions: dict[str, dict[str, float]] = {}
        for keyword, keyword_id in keyword_id_map.items():
            intents = classify_intents(keyword)
            intent_distributions[keyword] = intents
            for intent, confidence in intents.items():
                self._insight_repo.save_intent_signal(
                    keyword_id=keyword_id,
                    topic=topic,
                    country_code=country_code,
                    intent=intent,
                    confidence=confidence,
                )
            score = keyword_scores.get(keyword)
            if score is None:
                continue
            self._insight_repo.save_trend_snapshot(
                keyword_id=keyword_id,
                topic=topic,
                country_code=country_code,
                snapshot_date=date.today(),
                score=score.score,
                avg_views_per_day=score.avg_views_per_day,
                stability_index=score.stability_index,
                competition_index=score.competition_index,
            )
        return intent_distributions

    def build_and_persist_niche_insights(
        self,
        *,
        topic: str,
        country_code: str,
        niche_id: int,
        niche_name: str,
        niche_keywords: list[str],
        keyword_to_videos: dict[str, list[VideoDTO]],
        intent_distributions: dict[str, dict[str, float]],
        keyword_scores: dict[str, KeywordScoreDTO],
    ) -> NicheSemanticInsight:
        videos: list[VideoDTO] = []
        for keyword in niche_keywords:
            videos.extend(keyword_to_videos.get(keyword, []))

        comp = competition_intelligence(videos)
        avg_vpd = 0.0
        if niche_keywords:
            avg_vpd = sum(keyword_scores.get(kw, KeywordScoreDTO(
                keyword=kw,
                score=0.0,
                stability_score=0.0,
                stability_index=0.0,
                competition_score=0.0,
                competition_index=1.0,
                avg_views_per_day=0.0,
                views_median=0.0,
                views_std_dev=0.0,
            )).avg_views_per_day for kw in niche_keywords) / len(niche_keywords)

        history_values: list[float] = []
        for keyword in niche_keywords:
            history_values.extend(
                self._insight_repo.list_recent_keyword_scores(topic=topic, country_code=country_code, keyword=keyword, limit=8)
            )
        current_score = 0.0
        if niche_keywords:
            current_score = sum(keyword_scores.get(kw, KeywordScoreDTO(
                keyword=kw,
                score=0.0,
                stability_score=0.0,
                stability_index=0.0,
                competition_score=0.0,
                competition_index=1.0,
                avg_views_per_day=0.0,
                views_median=0.0,
                views_std_dev=0.0,
            )).score for kw in niche_keywords) / len(niche_keywords)
        persistence = trend_persistence_score(history_values, current_score)
        lifecycle = detect_lifecycle_stage(history_values, current_score)

        monetization = monetization_signals(
            keywords=niche_keywords,
            avg_views_per_day=avg_vpd,
            lifecycle_stage=lifecycle,
        )
        intent_set = {intent for kw in niche_keywords for intent in intent_distributions.get(kw, {}).keys()}
        intent_diversity = min(1.0, len(intent_set) / 6.0)
        cluster_size_signal = min(1.0, len(niche_keywords) / 8.0)
        saturation_index = max(0.0, min(1.0, comp["upload_frequency"] * comp["authority_concentration"]))
        rec = recommendation_scores(
            authority_concentration=comp["authority_concentration"],
            channel_dominance=comp["channel_dominance"],
            small_creator_opportunity=comp["small_creator_opportunity"],
            trend_persistence=persistence,
            evergreen_score=monetization["evergreen_score"],
            lifecycle_stage=lifecycle,
            saturation_index=saturation_index,
            intent_diversity=intent_diversity,
            cluster_size_signal=cluster_size_signal,
        )
        exp = build_explanation(
            final_score=rec["final_score"],
            ease_to_enter=rec["ease_to_enter"],
            long_term_opportunity=rec["long_term_opportunity"],
            content_scalability=rec["content_scalability"],
            channel_dominance=comp["channel_dominance"],
            authority_concentration=comp["authority_concentration"],
            lifecycle_stage=lifecycle,
        )

        self._insight_repo.save_competition_snapshot(
            niche_id=niche_id,
            topic=topic,
            country_code=country_code,
            channel_dominance=comp["channel_dominance"],
            upload_frequency=comp["upload_frequency"],
            authority_concentration=comp["authority_concentration"],
            small_creator_opportunity=comp["small_creator_opportunity"],
        )
        self._insight_repo.save_monetization_snapshot(
            niche_id=niche_id,
            topic=topic,
            country_code=country_code,
            affiliate_potential=monetization["affiliate_potential"],
            sponsorship_potential=monetization["sponsorship_potential"],
            cpm_estimation=monetization["cpm_estimation"],
            evergreen_score=monetization["evergreen_score"],
        )
        self._insight_repo.save_niche_explanation(
            niche_id=niche_id,
            topic=topic,
            country_code=country_code,
            lifecycle_stage=lifecycle,
            ease_to_enter=rec["ease_to_enter"],
            long_term_opportunity=rec["long_term_opportunity"],
            content_scalability=rec["content_scalability"],
            final_score=rec["final_score"],
            why_high=exp["why_high"],
            competition_reason=exp["competition_reason"],
            opportunities=exp["opportunities"],
        )
        return NicheSemanticInsight(
            lifecycle_stage=lifecycle,
            ease_to_enter=rec["ease_to_enter"],
            long_term_opportunity=rec["long_term_opportunity"],
            content_scalability=rec["content_scalability"],
            final_score=rec["final_score"],
            channel_dominance=comp["channel_dominance"],
            upload_frequency=comp["upload_frequency"],
            authority_concentration=comp["authority_concentration"],
            small_creator_opportunity=comp["small_creator_opportunity"],
            affiliate_potential=monetization["affiliate_potential"],
            sponsorship_potential=monetization["sponsorship_potential"],
            cpm_estimation=monetization["cpm_estimation"],
            evergreen_score=monetization["evergreen_score"],
            why_high=exp["why_high"],
            competition_reason=exp["competition_reason"],
            opportunities=exp["opportunities"],
        )
