from __future__ import annotations

from collections import defaultdict
from statistics import fmean
from typing import Any

from sqlalchemy import func, select

from src.infrastructure.errors import RepositoryError
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.models import (
    CompetitionSnapshot,
    IntentSignal,
    Keyword,
    KeywordNicheMap,
    MonetizationSnapshot,
    Niche,
    NicheExplanation,
    TrendSnapshot,
)


class RecommendationDataSQLAlchemyRepository:
    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def list_niche_feature_rows(self, *, topic: str | None, country_code: str | None) -> list[dict[str, Any]]:
        try:
            with self._session_manager.transaction() as db:
                niche_stmt = select(Niche)
                if topic:
                    niche_stmt = niche_stmt.where(Niche.topic == topic)
                if country_code:
                    niche_stmt = niche_stmt.where(Niche.country_code == country_code)
                niches = db.execute(niche_stmt).scalars().all()
                if not niches:
                    return []

                niche_ids = [int(item.id) for item in niches]
                explain_rows = db.execute(select(NicheExplanation).where(NicheExplanation.niche_id.in_(niche_ids))).scalars().all()
                comp_rows = db.execute(select(CompetitionSnapshot).where(CompetitionSnapshot.niche_id.in_(niche_ids))).scalars().all()
                money_rows = db.execute(select(MonetizationSnapshot).where(MonetizationSnapshot.niche_id.in_(niche_ids))).scalars().all()
                trend_rows = db.execute(select(TrendSnapshot).where(TrendSnapshot.niche_id.in_(niche_ids))).scalars().all()
                intent_counts = dict(
                    db.execute(
                        select(KeywordNicheMap.niche_id, func.count(func.distinct(IntentSignal.intent)))
                        .join(IntentSignal, IntentSignal.keyword_id == KeywordNicheMap.keyword_id)
                        .where(KeywordNicheMap.niche_id.in_(niche_ids))
                        .group_by(KeywordNicheMap.niche_id)
                    ).all()
                )

                explain_latest: dict[int, NicheExplanation] = {}
                for row in sorted(explain_rows, key=lambda x: x.created_at):
                    explain_latest[int(row.niche_id)] = row
                comp_latest: dict[int, CompetitionSnapshot] = {}
                for row in sorted(comp_rows, key=lambda x: x.created_at):
                    comp_latest[int(row.niche_id)] = row
                money_latest: dict[int, MonetizationSnapshot] = {}
                for row in sorted(money_rows, key=lambda x: x.created_at):
                    money_latest[int(row.niche_id)] = row
                trend_bucket: defaultdict[int, list[float]] = defaultdict(list)
                for row in trend_rows:
                    if row.score is not None:
                        trend_bucket[int(row.niche_id or 0)].append(float(row.score))

                output: list[dict[str, Any]] = []
                for niche in niches:
                    nid = int(niche.id)
                    exp = explain_latest.get(nid)
                    comp = comp_latest.get(nid)
                    mon = money_latest.get(nid)
                    trend_values = trend_bucket.get(nid, [])
                    trend_persistence = float(exp.long_term_opportunity) if exp is not None else 0.4
                    if trend_values:
                        trend_persistence = min(1.0, max(0.0, fmean(trend_values)))
                    monetization_potential = 0.0
                    if mon is not None:
                        monetization_potential = (
                            (0.35 * float(mon.affiliate_potential))
                            + (0.30 * float(mon.sponsorship_potential))
                            + (0.20 * float(mon.cpm_estimation))
                            + (0.15 * float(mon.evergreen_score))
                        )
                    output.append(
                        {
                            "id": nid,
                            "name": niche.name,
                            "topic": niche.topic,
                            "country_code": niche.country_code,
                            "lifecycle_stage": (exp.lifecycle_stage if exp is not None else "stable"),
                            "content_scalability": float(exp.content_scalability) if exp is not None else 0.4,
                            "long_term_opportunity": float(exp.long_term_opportunity) if exp is not None else 0.4,
                            "trend_persistence": trend_persistence,
                            "channel_dominance": float(comp.channel_dominance) if comp is not None else 0.5,
                            "authority_concentration": float(comp.authority_concentration) if comp is not None else 0.5,
                            "small_creator_opportunity": float(comp.small_creator_opportunity) if comp is not None else 0.4,
                            "competition_volatility": float(comp.upload_frequency) if comp is not None else 0.4,
                            "saturation_risk": max(0.0, min(1.0, float(niche.competition_index))),
                            "monetization_potential": max(0.0, min(1.0, monetization_potential)),
                            "sample_size_score": min(1.0, len(trend_values) / 8.0) if trend_values else 0.5,
                            "data_completeness": 1.0 if exp and comp and mon else 0.7,
                        }
                    )
                return output
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_keyword_feature_rows(self, *, topic: str | None, country_code: str | None) -> list[dict[str, Any]]:
        try:
            with self._session_manager.transaction() as db:
                stmt = select(Keyword)
                if topic:
                    stmt = stmt.where(Keyword.topic == topic)
                if country_code:
                    stmt = stmt.where(Keyword.country_code == country_code)
                keywords = db.execute(stmt).scalars().all()
                if not keywords:
                    return []

                keyword_ids = [int(item.id) for item in keywords]
                intent_counts = dict(
                    db.execute(
                        select(IntentSignal.keyword_id, func.count(func.distinct(IntentSignal.intent)))
                        .where(IntentSignal.keyword_id.in_(keyword_ids))
                        .group_by(IntentSignal.keyword_id)
                    ).all()
                )
                trend_rows = db.execute(select(TrendSnapshot).where(TrendSnapshot.keyword_id.in_(keyword_ids))).scalars().all()
                trend_bucket: defaultdict[int, list[float]] = defaultdict(list)
                for row in trend_rows:
                    if row.keyword_id is not None and row.score is not None:
                        trend_bucket[int(row.keyword_id)].append(float(row.score))

                output: list[dict[str, Any]] = []
                for item in keywords:
                    kid = int(item.id)
                    trend_values = trend_bucket.get(kid, [])
                    trend_persistence = min(1.0, max(0.0, fmean(trend_values))) if trend_values else float(item.score)
                    content_scalability = min(1.0, intent_counts.get(kid, 1) / 6.0)
                    output.append(
                        {
                            "id": kid,
                            "keyword": item.keyword,
                            "topic": item.topic,
                            "country_code": item.country_code,
                            "lifecycle_stage": "stable",
                            "content_scalability": content_scalability,
                            "long_term_opportunity": min(1.0, max(0.0, float(item.stability_score))),
                            "trend_persistence": trend_persistence,
                            "channel_dominance": min(1.0, max(0.0, float(item.competition_index))),
                            "authority_concentration": min(1.0, max(0.0, float(item.competition_index))),
                            "small_creator_opportunity": min(1.0, max(0.0, float(item.competition_score))),
                            "competition_volatility": min(1.0, max(0.0, float(item.competition_index))),
                            "saturation_risk": min(1.0, max(0.0, float(item.competition_index))),
                            "monetization_potential": min(1.0, max(0.0, float(item.score))),
                            "sample_size_score": min(1.0, len(trend_values) / 8.0) if trend_values else 0.5,
                            "data_completeness": 0.85,
                        }
                    )
                return output
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc

    def list_market_feature_rows(self, *, topic: str | None) -> list[dict[str, Any]]:
        try:
            niche_rows = self.list_niche_feature_rows(topic=topic, country_code=None)
            bucket: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
            for row in niche_rows:
                key = f"{row.get('country_code', 'US')} | {row.get('topic', '-')}"
                bucket[key].append(row)
            output: list[dict[str, Any]] = []
            for market, rows in bucket.items():
                output.append(
                    {
                        "market": market,
                        "lifecycle_stage": "stable",
                        "content_scalability": fmean([float(row.get("content_scalability", 0.0)) for row in rows]),
                        "long_term_opportunity": fmean([float(row.get("long_term_opportunity", 0.0)) for row in rows]),
                        "trend_persistence": fmean([float(row.get("trend_persistence", 0.0)) for row in rows]),
                        "channel_dominance": fmean([float(row.get("channel_dominance", 0.0)) for row in rows]),
                        "authority_concentration": fmean([float(row.get("authority_concentration", 0.0)) for row in rows]),
                        "small_creator_opportunity": fmean([float(row.get("small_creator_opportunity", 0.0)) for row in rows]),
                        "competition_volatility": fmean([float(row.get("competition_volatility", 0.0)) for row in rows]),
                        "saturation_risk": fmean([float(row.get("saturation_risk", 0.0)) for row in rows]),
                        "monetization_potential": fmean([float(row.get("monetization_potential", 0.0)) for row in rows]),
                        "sample_size_score": min(1.0, len(rows) / 10.0),
                        "data_completeness": 0.9,
                    }
                )
            return output
        except Exception as exc:
            raise RepositoryError(str(exc)) from exc
