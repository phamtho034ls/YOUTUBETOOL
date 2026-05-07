from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import text

from src.infrastructure.persistence.sqlalchemy.database import SessionManager


@dataclass(slots=True)
class HealthStatus:
    name: str
    ok: bool
    details: dict[str, Any]


def check_database(session_manager: SessionManager) -> HealthStatus:
    try:
        with session_manager.transaction() as session:
            session.execute(text("SELECT 1"))
        return HealthStatus(name="database", ok=True, details={"driver": "sqlalchemy"})
    except Exception as exc:  # pragma: no cover - defensive runtime protection
        return HealthStatus(name="database", ok=False, details={"error": str(exc)})


def check_redis(redis_url: str) -> HealthStatus:
    try:
        import redis

        client = redis.Redis.from_url(redis_url, decode_responses=True)
        pong = client.ping()
        return HealthStatus(name="redis", ok=bool(pong), details={"url": redis_url})
    except Exception as exc:  # pragma: no cover - defensive runtime protection
        return HealthStatus(name="redis", ok=False, details={"error": str(exc)})
