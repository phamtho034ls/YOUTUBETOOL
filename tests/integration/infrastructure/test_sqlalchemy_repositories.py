from __future__ import annotations

import os
import tempfile
import unittest

from src.application.dto.responses import KeywordScoreDTO, VideoDTO
from src.infrastructure.config.settings import get_settings
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.repositories.keyword_sqlalchemy_repo import KeywordSQLAlchemyRepository
from src.infrastructure.persistence.sqlalchemy.repositories.niche_sqlalchemy_repo import NicheSQLAlchemyRepository
from src.infrastructure.persistence.sqlalchemy.repositories.video_sqlalchemy_repo import VideoSQLAlchemyRepository


class TestSQLAlchemyRepositories(unittest.TestCase):
    def test_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "orm.db")
            os.environ["AUTOKEY_DATABASE_URL"] = f"sqlite:///{db_path}"
            get_settings.cache_clear()
            settings = get_settings()
            session_manager = SessionManager(settings)
            session_manager.bootstrap_schema()

            keyword_repo = KeywordSQLAlchemyRepository(session_manager)
            video_repo = VideoSQLAlchemyRepository(session_manager)
            niche_repo = NicheSQLAlchemyRepository(session_manager)

            keyword_id = keyword_repo.upsert_keyword_metrics(
                topic="smart home",
                country_code="US",
                item=KeywordScoreDTO(
                    keyword="smart plug under $20",
                    score=0.8,
                    stability_score=0.7,
                    stability_index=0.7,
                    competition_score=0.6,
                    competition_index=0.4,
                    avg_views_per_day=1200,
                    views_median=25000,
                    views_std_dev=1200,
                ),
            )
            video_repo.upsert_videos(
                keyword_id=keyword_id,
                videos=[
                    VideoDTO(
                        video_id="abc",
                        keyword="smart plug under $20",
                        title="demo",
                        channel_title="ch",
                        published_at="2026-01-01T00:00:00Z",
                        views=1000,
                        days_since_publish=10,
                        views_per_day=100.0,
                        source_order="relevance",
                        url="https://youtube.com/watch?v=abc",
                    )
                ],
            )
            niche_id = niche_repo.upsert_niche(
                topic="smart home",
                name="Smart Plug Budget",
                score=0.9,
                stability_score=0.7,
                competition_score=0.6,
                competition_index=0.4,
                gold_candidate=True,
                number_of_keywords=1,
                country_code="US",
            )
            niche_repo.map_keywords_to_niche(niche_id, [keyword_id])

            niches = niche_repo.list_niches(
                topic="smart home",
                country_code="US",
                min_score=0.0,
                min_stability=0.0,
                max_competition=1.0,
                order_by="score",
            )
            keywords = keyword_repo.list_keywords_for_niche(niche_id)
            videos = video_repo.list_videos_for_keyword(keyword_id)
            self.assertEqual(len(niches), 1)
            self.assertEqual(len(keywords), 1)
            self.assertEqual(len(videos), 1)
            session_manager.engine.dispose()


if __name__ == "__main__":
    unittest.main()
