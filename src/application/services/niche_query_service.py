from __future__ import annotations

from typing import Any

from src.application.dto.requests import ListNichesRequestDTO
from src.application.ports.keyword_repository import KeywordRepository
from src.application.ports.niche_repository import NicheRepository
from src.application.ports.semantic_insight_repository import SemanticInsightRepository
from src.application.ports.video_repository import VideoRepository


class NicheQueryService:
    def __init__(
        self,
        *,
        niche_repo: NicheRepository,
        keyword_repo: KeywordRepository,
        video_repo: VideoRepository,
        semantic_repo: SemanticInsightRepository,
    ) -> None:
        self._niche_repo = niche_repo
        self._keyword_repo = keyword_repo
        self._video_repo = video_repo
        self._semantic_repo = semantic_repo

    def list_topics(self) -> list[str]:
        return self._keyword_repo.list_topics()

    def list_niches(self, request: ListNichesRequestDTO) -> list[dict[str, Any]]:
        rows = self._niche_repo.list_niches(
            topic=request.topic,
            country_code=request.country_code,
            min_score=request.min_score,
            min_stability=request.min_stability,
            max_competition=request.max_competition,
            order_by=request.order_by,
        )
        enriched: list[dict[str, Any]] = []
        for row in rows:
            niche_id = int(row["id"])
            explain = self._semantic_repo.get_latest_niche_explanation(niche_id=niche_id) or {}
            intents = self._semantic_repo.list_niche_intents(niche_id=niche_id)
            row["intents"] = intents
            row.setdefault("lifecycle_stage", None)
            row.setdefault("ease_to_enter", 0.0)
            row.setdefault("long_term_opportunity", 0.0)
            row.setdefault("content_scalability", 0.0)
            row.setdefault("final_score", 0.0)
            row.setdefault("why_high", "")
            row.setdefault("competition_reason", "")
            row.setdefault("opportunities", "")
            row.update(explain)

            if request.lifecycle_stage and str(row.get("lifecycle_stage", "")).lower() != request.lifecycle_stage.lower():
                continue
            if request.min_ease_to_enter > 0 and float(row.get("ease_to_enter", 0.0)) < request.min_ease_to_enter:
                continue
            if request.intents:
                row_intents = {str(item).lower() for item in intents}
                wanted = {str(item).lower() for item in request.intents}
                if row_intents.isdisjoint(wanted):
                    continue
            enriched.append(row)
        return enriched

    def get_niche_explanation(self, niche_id: int) -> dict[str, Any]:
        return self._semantic_repo.get_latest_niche_explanation(niche_id=niche_id) or {}

    def list_keywords_for_niche(self, niche_id: int) -> list[dict[str, Any]]:
        return self._keyword_repo.list_keywords_for_niche(niche_id)

    def list_videos_for_keyword(self, keyword_id: int) -> list[dict[str, Any]]:
        return self._video_repo.list_videos_for_keyword(keyword_id)

    def update_niche_status(self, niche_id: int, status: str) -> None:
        self._niche_repo.update_niche_status(niche_id, status)

    def set_video_selected(self, video_row_id: int, selected: bool) -> None:
        self._video_repo.set_video_selected(video_row_id, selected)
