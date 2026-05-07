from __future__ import annotations

from datetime import date

from sqlalchemy import desc, select

from src.infrastructure.errors import RepositoryError
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.models import (
    CompetitionSnapshot,
    IntentSignal,
    Keyword,
    KeywordNicheMap,
    MonetizationSnapshot,
    NicheExplanation,
    TrendSnapshot,
)


class SemanticInsightSQLAlchemyRepository:
    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def list_recent_keyword_scores(self, *, topic: str, country_code: str, keyword: str, limit: int = 12) -> list[float]:
        try:
            with self._session_manager.transaction() as db:
                keyword_row = db.scalar(
                    select(Keyword).where(
                        Keyword.topic == topic,
                        Keyword.country_code == country_code,
                        Keyword.keyword == keyword,
                    )
                )
                if keyword_row is None:
                    return []
                rows = db.execute(
                    select(TrendSnapshot.score)
                    .where(TrendSnapshot.keyword_id == keyword_row.id)
                    .order_by(desc(TrendSnapshot.snapshot_date))
                    .limit(limit)
                ).scalars()
                return [float(value) for value in rows]
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def save_intent_signal(
        self,
        *,
        keyword_id: int,
        topic: str,
        country_code: str,
        intent: str,
        confidence: float,
    ) -> None:
        try:
            with self._session_manager.transaction() as db:
                db.add(
                    IntentSignal(
                        keyword_id=keyword_id,
                        topic=topic,
                        country_code=country_code,
                        intent=intent,
                        confidence=confidence,
                    )
                )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def save_trend_snapshot(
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
        niche_id: int | None = None,
    ) -> None:
        try:
            with self._session_manager.transaction() as db:
                db.add(
                    TrendSnapshot(
                        keyword_id=keyword_id,
                        niche_id=niche_id,
                        topic=topic,
                        country_code=country_code,
                        snapshot_date=snapshot_date,
                        score=score,
                        avg_views_per_day=avg_views_per_day,
                        stability_index=stability_index,
                        competition_index=competition_index,
                    )
                )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def save_competition_snapshot(
        self,
        *,
        niche_id: int,
        topic: str,
        country_code: str,
        channel_dominance: float,
        upload_frequency: float,
        authority_concentration: float,
        small_creator_opportunity: float,
    ) -> None:
        try:
            with self._session_manager.transaction() as db:
                db.add(
                    CompetitionSnapshot(
                        niche_id=niche_id,
                        topic=topic,
                        country_code=country_code,
                        channel_dominance=channel_dominance,
                        upload_frequency=upload_frequency,
                        authority_concentration=authority_concentration,
                        small_creator_opportunity=small_creator_opportunity,
                    )
                )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def save_monetization_snapshot(
        self,
        *,
        niche_id: int,
        topic: str,
        country_code: str,
        affiliate_potential: float,
        sponsorship_potential: float,
        cpm_estimation: float,
        evergreen_score: float,
    ) -> None:
        try:
            with self._session_manager.transaction() as db:
                db.add(
                    MonetizationSnapshot(
                        niche_id=niche_id,
                        topic=topic,
                        country_code=country_code,
                        affiliate_potential=affiliate_potential,
                        sponsorship_potential=sponsorship_potential,
                        cpm_estimation=cpm_estimation,
                        evergreen_score=evergreen_score,
                    )
                )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def save_niche_explanation(
        self,
        *,
        niche_id: int,
        topic: str,
        country_code: str,
        lifecycle_stage: str,
        ease_to_enter: float,
        long_term_opportunity: float,
        content_scalability: float,
        final_score: float,
        why_high: str,
        competition_reason: str,
        opportunities: str,
    ) -> None:
        try:
            with self._session_manager.transaction() as db:
                db.add(
                    NicheExplanation(
                        niche_id=niche_id,
                        topic=topic,
                        country_code=country_code,
                        lifecycle_stage=lifecycle_stage,
                        ease_to_enter=ease_to_enter,
                        long_term_opportunity=long_term_opportunity,
                        content_scalability=content_scalability,
                        final_score=final_score,
                        why_high=why_high,
                        competition_reason=competition_reason,
                        opportunities=opportunities,
                    )
                )
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def get_latest_niche_explanation(self, *, niche_id: int) -> dict[str, float | str] | None:
        try:
            with self._session_manager.transaction() as db:
                row = db.scalar(
                    select(NicheExplanation)
                    .where(NicheExplanation.niche_id == niche_id)
                    .order_by(NicheExplanation.created_at.desc())
                    .limit(1)
                )
                if row is None:
                    return None
                return {
                    "lifecycle_stage": row.lifecycle_stage,
                    "ease_to_enter": float(row.ease_to_enter),
                    "long_term_opportunity": float(row.long_term_opportunity),
                    "content_scalability": float(row.content_scalability),
                    "final_score": float(row.final_score),
                    "why_high": row.why_high,
                    "competition_reason": row.competition_reason,
                    "opportunities": row.opportunities,
                }
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_niche_intents(self, *, niche_id: int) -> list[str]:
        try:
            with self._session_manager.transaction() as db:
                rows = db.execute(
                    select(IntentSignal.intent)
                    .join(KeywordNicheMap, KeywordNicheMap.keyword_id == IntentSignal.keyword_id)
                    .where(KeywordNicheMap.niche_id == niche_id)
                    .distinct()
                ).scalars()
                return [str(value) for value in rows]
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
