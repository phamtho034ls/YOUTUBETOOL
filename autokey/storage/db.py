"""
SQLite storage for Niche Discovery Engine.
"""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.infrastructure.config.settings import get_settings


def _db_path() -> Path:
    p = get_settings().sqlite_path or os.getenv("AUTOKEY_SQLITE_PATH", "./data/autokey.db")
    p = p.strip()
    return Path(p).expanduser().resolve()


def _connect() -> sqlite3.Connection:
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return {str(row["name"]) for row in rows}


def _ensure_columns(conn: sqlite3.Connection, table: str, columns: dict[str, str]) -> None:
    existing = _table_columns(conn, table)
    for name, ddl in columns.items():
        if name not in existing:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")


def init_database() -> None:
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                topic TEXT NOT NULL,
                score REAL NOT NULL DEFAULT 0,
                trend_score REAL NOT NULL DEFAULT 0,
                stability_score REAL NOT NULL DEFAULT 0,
                competition_score REAL NOT NULL DEFAULT 0,
                competition_index REAL NOT NULL DEFAULT 1,
                avg_views_per_day REAL NOT NULL DEFAULT 0,
                views_median REAL NOT NULL DEFAULT 0,
                views_std_dev REAL NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                UNIQUE(keyword, topic)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword_id INTEGER NOT NULL,
                video_id TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                channel_title TEXT NOT NULL DEFAULT '',
                views INTEGER NOT NULL DEFAULT 0,
                published_at TEXT NOT NULL,
                days_since_publish INTEGER NOT NULL DEFAULT 365,
                views_per_day REAL NOT NULL DEFAULT 0,
                score REAL NOT NULL DEFAULT 0,
                selected INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(keyword_id) REFERENCES keywords(id),
                UNIQUE(keyword_id, video_id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS niches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                topic TEXT NOT NULL,
                score REAL NOT NULL DEFAULT 0,
                stability_score REAL NOT NULL DEFAULT 0,
                competition_score REAL NOT NULL DEFAULT 0,
                competition_index REAL NOT NULL DEFAULT 1,
                gold_candidate INTEGER NOT NULL DEFAULT 0,
                number_of_keywords INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                UNIQUE(name, topic)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS keyword_niche_map (
                keyword_id INTEGER NOT NULL,
                niche_id INTEGER NOT NULL,
                PRIMARY KEY(keyword_id, niche_id),
                FOREIGN KEY(keyword_id) REFERENCES keywords(id),
                FOREIGN KEY(niche_id) REFERENCES niches(id)
            )
            """
        )

        _ensure_columns(
            conn,
            "keywords",
            {
                "stability_score": "REAL NOT NULL DEFAULT 0",
                "competition_score": "REAL NOT NULL DEFAULT 0",
                "competition_index": "REAL NOT NULL DEFAULT 1",
                "avg_views_per_day": "REAL NOT NULL DEFAULT 0",
                "views_median": "REAL NOT NULL DEFAULT 0",
                "views_std_dev": "REAL NOT NULL DEFAULT 0",
                "trend_score": "REAL NOT NULL DEFAULT 0",
                "status": "TEXT NOT NULL DEFAULT 'pending'",
            },
        )
        _ensure_columns(
            conn,
            "videos",
            {
                "channel_title": "TEXT NOT NULL DEFAULT ''",
                "days_since_publish": "INTEGER NOT NULL DEFAULT 365",
                "views_per_day": "REAL NOT NULL DEFAULT 0",
                "selected": "INTEGER NOT NULL DEFAULT 0",
            },
        )
        _ensure_columns(
            conn,
            "niches",
            {
                "competition_index": "REAL NOT NULL DEFAULT 1",
                "gold_candidate": "INTEGER NOT NULL DEFAULT 0",
                "number_of_keywords": "INTEGER NOT NULL DEFAULT 0",
            },
        )

        conn.execute("CREATE INDEX IF NOT EXISTS idx_keywords_topic ON keywords(topic)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_keywords_score ON keywords(score DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_videos_keyword ON videos(keyword_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_niches_topic ON niches(topic)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_niches_score ON niches(score DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_map_niche ON keyword_niche_map(niche_id)")
        conn.commit()
    finally:
        conn.close()


def upsert_keyword_metrics(
    *,
    topic: str,
    keyword: str,
    score: float,
    stability_score: float,
    competition_score: float,
    competition_index: float,
    avg_views_per_day: float,
    views_median: float,
    views_std_dev: float,
    trend_score: float = 0.0,
    status: str = "pending",
) -> int:
    init_database()
    now = datetime.now(timezone.utc).isoformat()
    conn = _connect()
    try:
        conn.execute(
            """
            INSERT INTO keywords (
                keyword, topic, score, trend_score, stability_score,
                competition_score, competition_index, avg_views_per_day,
                views_median, views_std_dev, created_at, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(keyword, topic) DO UPDATE SET
                score=excluded.score,
                trend_score=excluded.trend_score,
                stability_score=excluded.stability_score,
                competition_score=excluded.competition_score,
                competition_index=excluded.competition_index,
                avg_views_per_day=excluded.avg_views_per_day,
                views_median=excluded.views_median,
                views_std_dev=excluded.views_std_dev,
                status=excluded.status
            """,
            (
                keyword,
                topic,
                score,
                trend_score,
                stability_score,
                competition_score,
                competition_index,
                avg_views_per_day,
                views_median,
                views_std_dev,
                now,
                status,
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT id FROM keywords WHERE keyword = ? AND topic = ?",
            (keyword, topic),
        ).fetchone()
        return int(row["id"])
    finally:
        conn.close()


def upsert_video_rows(keyword_id: int, videos: list[dict[str, Any]]) -> None:
    init_database()
    conn = _connect()
    try:
        for video in videos:
            conn.execute(
                """
                INSERT INTO videos (
                    keyword_id, video_id, title, url, channel_title, views, published_at,
                    days_since_publish, views_per_day, score, selected
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, COALESCE((SELECT selected FROM videos WHERE keyword_id = ? AND video_id = ?), 0))
                ON CONFLICT(keyword_id, video_id) DO UPDATE SET
                    title=excluded.title,
                    url=excluded.url,
                    channel_title=excluded.channel_title,
                    views=excluded.views,
                    published_at=excluded.published_at,
                    days_since_publish=excluded.days_since_publish,
                    views_per_day=excluded.views_per_day,
                    score=excluded.score
                """,
                (
                    keyword_id,
                    str(video["video_id"]),
                    str(video.get("title", "")),
                    str(video.get("url", "")),
                    str(video.get("channel_title", "")),
                    int(video.get("views", 0)),
                    str(video.get("published_at", "")),
                    int(video.get("days_since_publish", 365)),
                    float(video.get("views_per_day", 0.0)),
                    float(video.get("score", 0.0)),
                    keyword_id,
                    str(video["video_id"]),
                ),
            )
        conn.commit()
    finally:
        conn.close()


def clear_niches_for_topic(topic: str) -> None:
    init_database()
    conn = _connect()
    try:
        niche_rows = conn.execute("SELECT id FROM niches WHERE topic = ?", (topic,)).fetchall()
        niche_ids = [int(row["id"]) for row in niche_rows]
        for niche_id in niche_ids:
            conn.execute("DELETE FROM keyword_niche_map WHERE niche_id = ?", (niche_id,))
        conn.execute("DELETE FROM niches WHERE topic = ?", (topic,))
        conn.commit()
    finally:
        conn.close()


def upsert_niche(
    *,
    topic: str,
    name: str,
    score: float,
    stability_score: float,
    competition_score: float,
    competition_index: float,
    gold_candidate: bool,
    number_of_keywords: int,
    status: str = "pending",
) -> int:
    init_database()
    now = datetime.now(timezone.utc).isoformat()
    conn = _connect()
    try:
        conn.execute(
            """
            INSERT INTO niches (
                name, topic, score, stability_score, competition_score,
                competition_index, gold_candidate, number_of_keywords, created_at, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(name, topic) DO UPDATE SET
                score=excluded.score,
                stability_score=excluded.stability_score,
                competition_score=excluded.competition_score,
                competition_index=excluded.competition_index,
                gold_candidate=excluded.gold_candidate,
                number_of_keywords=excluded.number_of_keywords,
                status=excluded.status
            """,
            (
                name,
                topic,
                score,
                stability_score,
                competition_score,
                competition_index,
                1 if gold_candidate else 0,
                number_of_keywords,
                now,
                status,
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT id FROM niches WHERE topic = ? AND name = ?",
            (topic, name),
        ).fetchone()
        return int(row["id"])
    finally:
        conn.close()


def map_keywords_to_niche(niche_id: int, keyword_ids: list[int]) -> None:
    init_database()
    conn = _connect()
    try:
        conn.execute("DELETE FROM keyword_niche_map WHERE niche_id = ?", (niche_id,))
        for keyword_id in keyword_ids:
            conn.execute(
                """
                INSERT OR IGNORE INTO keyword_niche_map (keyword_id, niche_id)
                VALUES (?, ?)
                """,
                (keyword_id, niche_id),
            )
        conn.commit()
    finally:
        conn.close()


def list_niches(
    *,
    topic: str | None = None,
    min_score: float = 0.0,
    min_stability: float = 0.0,
    max_competition: float = 1.0,
    order_by: str = "score",
) -> list[dict[str, Any]]:
    init_database()
    sort_column = order_by if order_by in {"score", "stability_score", "competition_score", "created_at"} else "score"
    query = (
        "SELECT id, name, topic, score, stability_score, competition_score, competition_index, gold_candidate, "
        "number_of_keywords, created_at, status "
        "FROM niches WHERE score >= ? AND stability_score >= ? AND competition_index <= ?"
    )
    params: list[Any] = [min_score, min_stability, max_competition]
    if topic:
        query += " AND topic = ?"
        params.append(topic)
    query += f" ORDER BY {sort_column} DESC"

    conn = _connect()
    try:
        cur = conn.execute(query, params)
        rows = [dict(row) for row in cur.fetchall()]
        for row in rows:
            row["gold_candidate"] = bool(row.get("gold_candidate"))
        return rows
    finally:
        conn.close()


def list_keywords_for_niche(niche_id: int) -> list[dict[str, Any]]:
    init_database()
    conn = _connect()
    try:
        cur = conn.execute(
            """
            SELECT k.id, k.keyword, k.topic, k.score, k.stability_score, k.competition_score,
                   k.competition_index, k.avg_views_per_day, k.views_median, k.views_std_dev,
                   k.status, COUNT(v.id) AS video_count
            FROM keyword_niche_map m
            JOIN keywords k ON k.id = m.keyword_id
            LEFT JOIN videos v ON v.keyword_id = k.id
            WHERE m.niche_id = ?
            GROUP BY k.id
            ORDER BY k.score DESC
            """,
            (niche_id,),
        )
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def list_videos_for_keyword(keyword_id: int) -> list[dict[str, Any]]:
    init_database()
    conn = _connect()
    try:
        cur = conn.execute(
            """
            SELECT id, keyword_id, video_id, title, url, channel_title, views, published_at,
                   days_since_publish, views_per_day, score, selected
            FROM videos
            WHERE keyword_id = ?
            ORDER BY views_per_day DESC, views DESC
            """,
            (keyword_id,),
        )
        rows = [dict(row) for row in cur.fetchall()]
        for row in rows:
            row["selected"] = bool(row["selected"])
        return rows
    finally:
        conn.close()


def list_topics() -> list[str]:
    init_database()
    conn = _connect()
    try:
        cur = conn.execute("SELECT DISTINCT topic FROM keywords ORDER BY topic ASC")
        return [str(row["topic"]) for row in cur.fetchall()]
    finally:
        conn.close()


def update_niche_status(niche_id: int, status: str) -> None:
    init_database()
    conn = _connect()
    try:
        conn.execute("UPDATE niches SET status = ? WHERE id = ?", (status, niche_id))
        conn.commit()
    finally:
        conn.close()


def set_video_selected(video_row_id: int, selected: bool) -> None:
    init_database()
    conn = _connect()
    try:
        conn.execute("UPDATE videos SET selected = ? WHERE id = ?", (1 if selected else 0, video_row_id))
        conn.commit()
    finally:
        conn.close()


# Backward-compatible alias used by previous version.
def upsert_keyword(topic: str, keyword: str, score: float, trend_score: float, status: str = "pending") -> int:
    return upsert_keyword_metrics(
        topic=topic,
        keyword=keyword,
        score=score,
        stability_score=score,
        competition_score=0.5,
        competition_index=0.5,
        avg_views_per_day=trend_score,
        views_median=0.0,
        views_std_dev=0.0,
        trend_score=trend_score,
        status=status,
    )


def list_keywords(topic: str | None = None, min_score: float | None = None, order_by: str = "score") -> list[dict[str, Any]]:
    init_database()
    sort_column = order_by if order_by in {"score", "stability_score", "created_at"} else "score"
    query = "SELECT k.*, COUNT(v.id) AS video_count FROM keywords k LEFT JOIN videos v ON v.keyword_id = k.id WHERE 1=1"
    params: list[Any] = []
    if topic:
        query += " AND k.topic = ?"
        params.append(topic)
    if min_score is not None:
        query += " AND k.score >= ?"
        params.append(min_score)
    query += f" GROUP BY k.id ORDER BY k.{sort_column} DESC"
    conn = _connect()
    try:
        cur = conn.execute(query, params)
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()
