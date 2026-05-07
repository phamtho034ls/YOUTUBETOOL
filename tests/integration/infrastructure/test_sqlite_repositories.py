from __future__ import annotations

import os
import tempfile
import unittest

from autokey.storage.db import init_database
from src.application.dto.responses import KeywordScoreDTO, VideoDTO
from src.infrastructure.config.settings import get_settings
from src.infrastructure.persistence.sqlite.repositories.keyword_sqlite_repo import KeywordSQLiteRepository
from src.infrastructure.persistence.sqlite.repositories.niche_sqlite_repo import NicheSQLiteRepository
from src.infrastructure.persistence.sqlite.repositories.video_sqlite_repo import VideoSQLiteRepository


class TestSQLiteRepositories(unittest.TestCase):
    def test_keyword_video_niche_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tempdir:
            db_path = os.path.join(tempdir, "test.db")
            os.environ["AUTOKEY_SQLITE_PATH"] = db_path
            get_settings.cache_clear()
            init_database()

            keyword_repo = KeywordSQLiteRepository()
            video_repo = VideoSQLiteRepository()
            niche_repo = NicheSQLiteRepository()

            keyword_id = keyword_repo.upsert_keyword_metrics(
                topic="t1",
                item=KeywordScoreDTO(
                    keyword="k1",
                    score=0.5,
                    stability_score=0.5,
                    stability_index=0.5,
                    competition_score=0.5,
                    competition_index=0.5,
                    avg_views_per_day=1.0,
                    views_median=10.0,
                    views_std_dev=2.0,
                ),
            )
            video_repo.upsert_videos(
                keyword_id=keyword_id,
                videos=[
                    VideoDTO(
                        video_id="v1",
                        keyword="k1",
                        title="Video",
                        channel_title="Ch",
                        published_at="2026-01-01T00:00:00Z",
                        views=100,
                        days_since_publish=10,
                        views_per_day=10.0,
                        source_order="relevance",
                        url="https://youtube.com/watch?v=v1",
                    )
                ],
            )
            niche_id = niche_repo.upsert_niche(
                topic="t1",
                name="n1",
                score=0.7,
                stability_score=0.7,
                competition_score=0.7,
                competition_index=0.3,
                gold_candidate=True,
                number_of_keywords=1,
            )
            niche_repo.map_keywords_to_niche(niche_id, [keyword_id])

            niches = niche_repo.list_niches(
                topic="t1",
                min_score=0.0,
                min_stability=0.0,
                max_competition=1.0,
                order_by="score",
            )
            videos = video_repo.list_videos_for_keyword(keyword_id)
            self.assertEqual(len(niches), 1)
            self.assertEqual(len(videos), 1)


if __name__ == "__main__":
    unittest.main()
