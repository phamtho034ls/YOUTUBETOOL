from __future__ import annotations

from contextlib import asynccontextmanager, contextmanager
from typing import AsyncIterator, Iterator

from sqlalchemy import Engine, create_engine, inspect, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from src.infrastructure.config.settings import Settings, get_settings
from src.infrastructure.persistence.sqlalchemy.models import Base


def build_sync_engine(settings: Settings | None = None) -> Engine:
    cfg = settings or get_settings()
    url = cfg.effective_database_url
    is_sqlite = url.startswith("sqlite")
    engine_kwargs: dict[str, object] = {"pool_pre_ping": True}
    if is_sqlite:
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        engine_kwargs.update(
            {
                "pool_size": cfg.db_pool_size,
                "max_overflow": cfg.db_max_overflow,
                "pool_timeout": cfg.db_pool_timeout,
                "pool_recycle": cfg.db_pool_recycle,
            }
        )
    return create_engine(url, **engine_kwargs)


def build_async_engine(settings: Settings | None = None) -> AsyncEngine:
    cfg = settings or get_settings()
    async_url = cfg.async_database_url.strip()
    if not async_url:
        sync_url = cfg.effective_database_url
        if sync_url.startswith("sqlite:///"):
            async_url = sync_url.replace("sqlite:///", "sqlite+aiosqlite:///")
        elif sync_url.startswith("postgresql://"):
            async_url = sync_url.replace("postgresql://", "postgresql+asyncpg://")
        else:
            async_url = sync_url
    return create_async_engine(async_url, pool_pre_ping=True)


class SessionManager:
    def __init__(self, settings: Settings | None = None) -> None:
        self._engine = build_sync_engine(settings)
        self._session_factory = sessionmaker(bind=self._engine, autoflush=False, autocommit=False)

    @property
    def engine(self) -> Engine:
        return self._engine

    def session(self) -> Session:
        return self._session_factory()

    @contextmanager
    def transaction(self) -> Iterator[Session]:
        db = self.session()
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def bootstrap_schema(self) -> None:
        Base.metadata.create_all(bind=self._engine)
        self._ensure_legacy_compatibility()

    def _ensure_legacy_compatibility(self) -> None:
        if not str(self._engine.url).startswith("sqlite"):
            return
        inspector = inspect(self._engine)
        with self._engine.begin() as conn:
            if "keywords" in inspector.get_table_names():
                cols = {col["name"] for col in inspector.get_columns("keywords")}
                if "run_id" not in cols:
                    conn.execute(text("ALTER TABLE keywords ADD COLUMN run_id INTEGER"))
                if "country_code" not in cols:
                    conn.execute(text("ALTER TABLE keywords ADD COLUMN country_code TEXT NOT NULL DEFAULT 'US'"))
                if "updated_at" not in cols:
                    conn.execute(text("ALTER TABLE keywords ADD COLUMN updated_at TEXT"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_keywords_topic_country ON keywords(topic, country_code)"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_keywords_score ON keywords(score)"))

            if "niches" in inspector.get_table_names():
                cols = {col["name"] for col in inspector.get_columns("niches")}
                if "run_id" not in cols:
                    conn.execute(text("ALTER TABLE niches ADD COLUMN run_id INTEGER"))
                if "country_code" not in cols:
                    conn.execute(text("ALTER TABLE niches ADD COLUMN country_code TEXT NOT NULL DEFAULT 'US'"))
                if "updated_at" not in cols:
                    conn.execute(text("ALTER TABLE niches ADD COLUMN updated_at TEXT"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_niches_topic_country ON niches(topic, country_code)"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_niches_score ON niches(score)"))

            if "videos" in inspector.get_table_names():
                cols = {col["name"] for col in inspector.get_columns("videos")}
                if "run_id" not in cols:
                    conn.execute(text("ALTER TABLE videos ADD COLUMN run_id INTEGER"))
                if "created_at" not in cols:
                    conn.execute(text("ALTER TABLE videos ADD COLUMN created_at TEXT"))
                if "updated_at" not in cols:
                    conn.execute(text("ALTER TABLE videos ADD COLUMN updated_at TEXT"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_videos_keyword_score ON videos(keyword_id, score)"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_videos_keyword_vpd ON videos(keyword_id, views_per_day)"))

            if "keyword_niche_map" in inspector.get_table_names():
                cols = {col["name"] for col in inspector.get_columns("keyword_niche_map")}
                if "created_at" not in cols:
                    conn.execute(text("ALTER TABLE keyword_niche_map ADD COLUMN created_at TEXT"))
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_keyword_niche_map_niche_id ON keyword_niche_map(niche_id)"))


class AsyncSessionManager:
    def __init__(self, settings: Settings | None = None) -> None:
        self._engine = build_async_engine(settings)
        self._session_factory = async_sessionmaker(bind=self._engine, expire_on_commit=False)

    @property
    def engine(self) -> AsyncEngine:
        return self._engine

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[AsyncSession]:
        async with self._session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
