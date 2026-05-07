"""initial schema

Revision ID: 0001_initial_schema
Revises: None
Create Date: 2026-05-07 22:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "discovery_runs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        sa.Column("country_name", sa.String(length=64), nullable=False),
        sa.Column("months_back", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("min_keywords", sa.Integer(), nullable=False, server_default="100"),
        sa.Column("max_keywords", sa.Integer(), nullable=False, server_default="300"),
        sa.Column("max_results_per_order", sa.Integer(), nullable=False, server_default="6"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="running"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("keywords_discovered", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("videos_indexed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("niches_discovered", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("gold_candidates", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_discovery_runs_topic", "discovery_runs", ["topic"])
    op.create_index("ix_discovery_runs_country_code", "discovery_runs", ["country_code"])
    op.create_index("ix_discovery_runs_status", "discovery_runs", ["status"])

    op.create_table(
        "keywords",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("discovery_runs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("keyword", sa.String(length=500), nullable=False),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False, server_default="US"),
        sa.Column("score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("trend_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("stability_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("competition_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("competition_index", sa.Float(), nullable=False, server_default="1"),
        sa.Column("avg_views_per_day", sa.Float(), nullable=False, server_default="0"),
        sa.Column("views_median", sa.Float(), nullable=False, server_default="0"),
        sa.Column("views_std_dev", sa.Float(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("topic", "country_code", "keyword", name="uq_keyword_topic_country"),
    )
    op.create_index("ix_keywords_topic_country", "keywords", ["topic", "country_code"])
    op.create_index("ix_keywords_score", "keywords", ["score"])
    op.create_index("ix_keywords_created_at", "keywords", ["created_at"])
    op.create_index("ix_keywords_country_code", "keywords", ["country_code"])
    op.create_index("ix_keywords_run_id", "keywords", ["run_id"])

    op.create_table(
        "niches",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("discovery_runs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False, server_default="US"),
        sa.Column("score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("stability_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("competition_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("competition_index", sa.Float(), nullable=False, server_default="1"),
        sa.Column("gold_candidate", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("number_of_keywords", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("topic", "country_code", "name", name="uq_niche_topic_country_name"),
    )
    op.create_index("ix_niches_topic_country", "niches", ["topic", "country_code"])
    op.create_index("ix_niches_score", "niches", ["score"])
    op.create_index("ix_niches_created_at", "niches", ["created_at"])
    op.create_index("ix_niches_country_code", "niches", ["country_code"])
    op.create_index("ix_niches_run_id", "niches", ["run_id"])

    op.create_table(
        "videos",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("discovery_runs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("keyword_id", sa.Integer(), sa.ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False),
        sa.Column("video_id", sa.String(length=64), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("channel_title", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("views", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("days_since_publish", sa.Integer(), nullable=False, server_default="365"),
        sa.Column("views_per_day", sa.Float(), nullable=False, server_default="0"),
        sa.Column("score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("selected", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("keyword_id", "video_id", name="uq_video_keyword_video_id"),
    )
    op.create_index("ix_videos_keyword_score", "videos", ["keyword_id", "score"])
    op.create_index("ix_videos_keyword_vpd", "videos", ["keyword_id", "views_per_day"])
    op.create_index("ix_videos_published_at", "videos", ["published_at"])
    op.create_index("ix_videos_run_id", "videos", ["run_id"])

    op.create_table(
        "keyword_niche_map",
        sa.Column("keyword_id", sa.Integer(), sa.ForeignKey("keywords.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("niche_id", sa.Integer(), sa.ForeignKey("niches.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_keyword_niche_map_niche_id", "keyword_niche_map", ["niche_id"])

    op.create_table(
        "trend_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("discovery_runs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("keyword_id", sa.Integer(), sa.ForeignKey("keywords.id", ondelete="SET NULL"), nullable=True),
        sa.Column("niche_id", sa.Integer(), sa.ForeignKey("niches.id", ondelete="SET NULL"), nullable=True),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False, server_default="US"),
        sa.Column("snapshot_date", sa.Date(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("avg_views_per_day", sa.Float(), nullable=False, server_default="0"),
        sa.Column("stability_index", sa.Float(), nullable=False, server_default="0"),
        sa.Column("competition_index", sa.Float(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_trend_topic_country_date", "trend_snapshots", ["topic", "country_code", "snapshot_date"])
    op.create_index("ix_trend_keyword_date", "trend_snapshots", ["keyword_id", "snapshot_date"])
    op.create_index("ix_trend_niche_date", "trend_snapshots", ["niche_id", "snapshot_date"])
    op.create_index("ix_trend_run_id", "trend_snapshots", ["run_id"])


def downgrade() -> None:
    op.drop_index("ix_trend_run_id", table_name="trend_snapshots")
    op.drop_index("ix_trend_niche_date", table_name="trend_snapshots")
    op.drop_index("ix_trend_keyword_date", table_name="trend_snapshots")
    op.drop_index("ix_trend_topic_country_date", table_name="trend_snapshots")
    op.drop_table("trend_snapshots")

    op.drop_index("ix_keyword_niche_map_niche_id", table_name="keyword_niche_map")
    op.drop_table("keyword_niche_map")

    op.drop_index("ix_videos_run_id", table_name="videos")
    op.drop_index("ix_videos_published_at", table_name="videos")
    op.drop_index("ix_videos_keyword_vpd", table_name="videos")
    op.drop_index("ix_videos_keyword_score", table_name="videos")
    op.drop_table("videos")

    op.drop_index("ix_niches_run_id", table_name="niches")
    op.drop_index("ix_niches_country_code", table_name="niches")
    op.drop_index("ix_niches_created_at", table_name="niches")
    op.drop_index("ix_niches_score", table_name="niches")
    op.drop_index("ix_niches_topic_country", table_name="niches")
    op.drop_table("niches")

    op.drop_index("ix_keywords_run_id", table_name="keywords")
    op.drop_index("ix_keywords_country_code", table_name="keywords")
    op.drop_index("ix_keywords_created_at", table_name="keywords")
    op.drop_index("ix_keywords_score", table_name="keywords")
    op.drop_index("ix_keywords_topic_country", table_name="keywords")
    op.drop_table("keywords")

    op.drop_index("ix_discovery_runs_status", table_name="discovery_runs")
    op.drop_index("ix_discovery_runs_country_code", table_name="discovery_runs")
    op.drop_index("ix_discovery_runs_topic", table_name="discovery_runs")
    op.drop_table("discovery_runs")
