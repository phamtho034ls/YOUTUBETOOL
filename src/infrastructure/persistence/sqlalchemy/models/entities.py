from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.persistence.sqlalchemy.models.base import Base, TimestampMixin, utcnow


class DiscoveryRun(Base, TimestampMixin):
    __tablename__ = "discovery_runs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, index=True)
    country_name: Mapped[str] = mapped_column(String(64), nullable=False)
    months_back: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    min_keywords: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    max_keywords: Mapped[int] = mapped_column(Integer, nullable=False, default=300)
    max_results_per_order: Mapped[int] = mapped_column(Integer, nullable=False, default=6)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="running", index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    keywords_discovered: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    videos_indexed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    niches_discovered: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    gold_candidates: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(Text)


class Keyword(Base, TimestampMixin):
    __tablename__ = "keywords"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("discovery_runs.id", ondelete="SET NULL"), index=True)
    keyword: Mapped[str] = mapped_column(String(500), nullable=False)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, index=True, default="US")
    score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    trend_score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    stability_score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    competition_score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    competition_index: Mapped[float] = mapped_column(Float, nullable=False, default=1)
    avg_views_per_day: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    views_median: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    views_std_dev: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")

    videos: Mapped[list["Video"]] = relationship(back_populates="keyword_ref")
    niches: Mapped[list["KeywordNicheMap"]] = relationship(back_populates="keyword_ref", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("topic", "country_code", "keyword", name="uq_keyword_topic_country"),
        Index("ix_keywords_topic_country", "topic", "country_code"),
        Index("ix_keywords_score", "score"),
        Index("ix_keywords_created_at", "created_at"),
    )


class Video(Base, TimestampMixin):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("discovery_runs.id", ondelete="SET NULL"), index=True)
    keyword_id: Mapped[int] = mapped_column(ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False)
    video_id: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    channel_title: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    views: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    days_since_publish: Mapped[int] = mapped_column(Integer, nullable=False, default=365)
    views_per_day: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    selected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    keyword_ref: Mapped[Keyword] = relationship(back_populates="videos")

    __table_args__ = (
        UniqueConstraint("keyword_id", "video_id", name="uq_video_keyword_video_id"),
        Index("ix_videos_keyword_score", "keyword_id", "score"),
        Index("ix_videos_keyword_vpd", "keyword_id", "views_per_day"),
        Index("ix_videos_published_at", "published_at"),
    )


class Niche(Base, TimestampMixin):
    __tablename__ = "niches"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("discovery_runs.id", ondelete="SET NULL"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, index=True, default="US")
    score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    stability_score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    competition_score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    competition_index: Mapped[float] = mapped_column(Float, nullable=False, default=1)
    gold_candidate: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    number_of_keywords: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")

    keywords: Mapped[list["KeywordNicheMap"]] = relationship(back_populates="niche_ref", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("topic", "country_code", "name", name="uq_niche_topic_country_name"),
        Index("ix_niches_topic_country", "topic", "country_code"),
        Index("ix_niches_score", "score"),
        Index("ix_niches_created_at", "created_at"),
    )


class KeywordNicheMap(Base):
    __tablename__ = "keyword_niche_map"

    keyword_id: Mapped[int] = mapped_column(ForeignKey("keywords.id", ondelete="CASCADE"), primary_key=True)
    niche_id: Mapped[int] = mapped_column(ForeignKey("niches.id", ondelete="CASCADE"), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    keyword_ref: Mapped[Keyword] = relationship(back_populates="niches")
    niche_ref: Mapped[Niche] = relationship(back_populates="keywords")

    __table_args__ = (Index("ix_keyword_niche_map_niche_id", "niche_id"),)


class TrendSnapshot(Base):
    __tablename__ = "trend_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("discovery_runs.id", ondelete="SET NULL"), index=True)
    keyword_id: Mapped[int | None] = mapped_column(ForeignKey("keywords.id", ondelete="SET NULL"), index=True)
    niche_id: Mapped[int | None] = mapped_column(ForeignKey("niches.id", ondelete="SET NULL"), index=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, index=True, default="US")
    snapshot_date: Mapped[date] = mapped_column(Date, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    avg_views_per_day: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    stability_index: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    competition_index: Mapped[float] = mapped_column(Float, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        Index("ix_trend_topic_country_date", "topic", "country_code", "snapshot_date"),
        Index("ix_trend_keyword_date", "keyword_id", "snapshot_date"),
        Index("ix_trend_niche_date", "niche_id", "snapshot_date"),
    )


class IntentSignal(Base, TimestampMixin):
    __tablename__ = "intent_signals"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    keyword_id: Mapped[int] = mapped_column(ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False, index=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, default="US", index=True)
    intent: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    __table_args__ = (Index("ix_intent_topic_country_intent", "topic", "country_code", "intent"),)


class CompetitionSnapshot(Base, TimestampMixin):
    __tablename__ = "competition_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    niche_id: Mapped[int] = mapped_column(ForeignKey("niches.id", ondelete="CASCADE"), nullable=False, index=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, default="US", index=True)
    channel_dominance: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    upload_frequency: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    authority_concentration: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    small_creator_opportunity: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class MonetizationSnapshot(Base, TimestampMixin):
    __tablename__ = "monetization_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    niche_id: Mapped[int] = mapped_column(ForeignKey("niches.id", ondelete="CASCADE"), nullable=False, index=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, default="US", index=True)
    affiliate_potential: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    sponsorship_potential: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    cpm_estimation: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    evergreen_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class NicheExplanation(Base, TimestampMixin):
    __tablename__ = "niche_explanations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    niche_id: Mapped[int] = mapped_column(ForeignKey("niches.id", ondelete="CASCADE"), nullable=False, index=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False, default="US", index=True)
    lifecycle_stage: Mapped[str] = mapped_column(String(32), nullable=False)
    ease_to_enter: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    long_term_opportunity: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    content_scalability: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    final_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    why_high: Mapped[str] = mapped_column(Text, nullable=False, default="")
    competition_reason: Mapped[str] = mapped_column(Text, nullable=False, default="")
    opportunities: Mapped[str] = mapped_column(Text, nullable=False, default="")
