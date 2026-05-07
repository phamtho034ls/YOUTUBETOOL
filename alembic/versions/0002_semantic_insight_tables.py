"""semantic insight tables

Revision ID: 0002_semantic_insight_tables
Revises: 0001_initial_schema
Create Date: 2026-05-07 23:30:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0002_semantic_insight_tables"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "intent_signals",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("keyword_id", sa.Integer(), sa.ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False, server_default="US"),
        sa.Column("intent", sa.String(length=64), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_intent_signals_keyword_id", "intent_signals", ["keyword_id"])
    op.create_index("ix_intent_signals_country_code", "intent_signals", ["country_code"])
    op.create_index("ix_intent_signals_intent", "intent_signals", ["intent"])
    op.create_index("ix_intent_topic_country_intent", "intent_signals", ["topic", "country_code", "intent"])

    op.create_table(
        "competition_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("niche_id", sa.Integer(), sa.ForeignKey("niches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False, server_default="US"),
        sa.Column("channel_dominance", sa.Float(), nullable=False, server_default="0"),
        sa.Column("upload_frequency", sa.Float(), nullable=False, server_default="0"),
        sa.Column("authority_concentration", sa.Float(), nullable=False, server_default="0"),
        sa.Column("small_creator_opportunity", sa.Float(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_competition_snapshots_niche_id", "competition_snapshots", ["niche_id"])
    op.create_index("ix_competition_snapshots_country_code", "competition_snapshots", ["country_code"])

    op.create_table(
        "monetization_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("niche_id", sa.Integer(), sa.ForeignKey("niches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False, server_default="US"),
        sa.Column("affiliate_potential", sa.Float(), nullable=False, server_default="0"),
        sa.Column("sponsorship_potential", sa.Float(), nullable=False, server_default="0"),
        sa.Column("cpm_estimation", sa.Float(), nullable=False, server_default="0"),
        sa.Column("evergreen_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_monetization_snapshots_niche_id", "monetization_snapshots", ["niche_id"])
    op.create_index("ix_monetization_snapshots_country_code", "monetization_snapshots", ["country_code"])

    op.create_table(
        "niche_explanations",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("niche_id", sa.Integer(), sa.ForeignKey("niches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False, server_default="US"),
        sa.Column("lifecycle_stage", sa.String(length=32), nullable=False),
        sa.Column("ease_to_enter", sa.Float(), nullable=False, server_default="0"),
        sa.Column("long_term_opportunity", sa.Float(), nullable=False, server_default="0"),
        sa.Column("content_scalability", sa.Float(), nullable=False, server_default="0"),
        sa.Column("final_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("why_high", sa.Text(), nullable=False, server_default=""),
        sa.Column("competition_reason", sa.Text(), nullable=False, server_default=""),
        sa.Column("opportunities", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_niche_explanations_niche_id", "niche_explanations", ["niche_id"])
    op.create_index("ix_niche_explanations_country_code", "niche_explanations", ["country_code"])


def downgrade() -> None:
    op.drop_index("ix_niche_explanations_country_code", table_name="niche_explanations")
    op.drop_index("ix_niche_explanations_niche_id", table_name="niche_explanations")
    op.drop_table("niche_explanations")

    op.drop_index("ix_monetization_snapshots_country_code", table_name="monetization_snapshots")
    op.drop_index("ix_monetization_snapshots_niche_id", table_name="monetization_snapshots")
    op.drop_table("monetization_snapshots")

    op.drop_index("ix_competition_snapshots_country_code", table_name="competition_snapshots")
    op.drop_index("ix_competition_snapshots_niche_id", table_name="competition_snapshots")
    op.drop_table("competition_snapshots")

    op.drop_index("ix_intent_topic_country_intent", table_name="intent_signals")
    op.drop_index("ix_intent_signals_intent", table_name="intent_signals")
    op.drop_index("ix_intent_signals_country_code", table_name="intent_signals")
    op.drop_index("ix_intent_signals_keyword_id", table_name="intent_signals")
    op.drop_table("intent_signals")
