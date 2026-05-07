from __future__ import annotations

import logging
from dataclasses import dataclass

from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.application.dto.responses import ClusterDTO, KeywordScoreDTO, NicheDiscoveryResponseDTO, VideoDTO
from src.application.exceptions import UseCaseExecutionError, UseCaseInputError
from src.application.mappers.domain_mapper import keyword_score_dict_to_dto
from src.application.ports.cache import CachePort
from src.application.ports.clustering_gateway import ClusteringGateway
from src.application.ports.embedding_gateway import EmbeddingGateway
from src.application.ports.keyword_miner_gateway import KeywordMinerGateway
from src.application.ports.keyword_repository import KeywordRepository
from src.application.ports.niche_repository import NicheRepository
from src.application.ports.semantic_insight_repository import SemanticInsightRepository
from src.application.ports.video_repository import VideoRepository
from src.application.ports.youtube_gateway import YouTubeGateway
from src.application.services.semantic_enrichment_service import SemanticEnrichmentService
from src.application.services.semantic_expansion_service import SemanticExpansionService
from src.infrastructure.errors import InfrastructureError

from autokey.scorer import score_keywords, score_niches


@dataclass(slots=True)
class DiscoveryComputeResult:
    scoped_topic: str
    keyword_to_videos: dict[str, list[VideoDTO]]
    keyword_scores: dict[str, KeywordScoreDTO]
    clusters: list[ClusterDTO]
    niche_scores: list[object]
    videos_indexed: int


class NicheDiscoveryService:
    def __init__(
        self,
        *,
        miner: KeywordMinerGateway,
        youtube: YouTubeGateway,
        clusterer: ClusteringGateway,
        keyword_repo: KeywordRepository,
        video_repo: VideoRepository,
        niche_repo: NicheRepository,
        cache: CachePort,
        embedding_gateway: EmbeddingGateway | None = None,
        semantic_insight_repo: SemanticInsightRepository | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self._miner = miner
        self._youtube = youtube
        self._clusterer = clusterer
        self._keyword_repo = keyword_repo
        self._video_repo = video_repo
        self._niche_repo = niche_repo
        self._cache = cache
        self._semantic_expansion = SemanticExpansionService(embedding_gateway) if embedding_gateway is not None else None
        self._semantic_enrichment = (
            SemanticEnrichmentService(semantic_insight_repo) if semantic_insight_repo is not None else None
        )
        self._logger = logger or logging.getLogger(__name__)

    def run(self, request: NicheDiscoveryRequestDTO) -> NicheDiscoveryResponseDTO:
        try:
            validated = NicheDiscoveryRequestDTO.model_validate(request)
        except Exception as exc:
            raise UseCaseInputError(str(exc)) from exc

        try:
            computed = self._compute(validated)
            return self._persist(validated, computed)
        except InfrastructureError:
            raise
        except Exception as exc:
            raise UseCaseExecutionError(str(exc)) from exc

    def _compute(self, request: NicheDiscoveryRequestDTO) -> DiscoveryComputeResult:
        scoped_topic = f"{request.topic} | {request.country_name} | last_{request.months_back}m"
        cache_key = (
            f"run:{request.topic}:{request.country_code}:{request.country_name}:"
            f"{request.months_back}:{request.min_keywords}:{request.max_keywords}:{request.max_results_per_order}"
        )
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        keywords = self._miner.mine_keywords(
            request.topic,
            country_name=request.country_name,
            min_count=request.min_keywords,
            max_count=request.max_keywords,
        )
        if self._semantic_expansion is not None:
            keywords = self._semantic_expansion.expand(
                topic=request.topic,
                country_name=request.country_name,
                seed_keywords=keywords,
                target_count=request.max_keywords,
            )[: request.max_keywords]

        keyword_to_videos: dict[str, list[VideoDTO]] = {}
        videos_indexed = 0
        for keyword in keywords:
            videos = self._youtube.fetch_keyword_videos(
                keyword,
                max_results=request.max_results_per_order,
                orders=request.orders,
                region_code=request.country_code,
                months_back=request.months_back,
            )
            keyword_to_videos[keyword] = videos
            videos_indexed += len(videos)

        score_input = {
            keyword: [video for video in videos]
            for keyword, videos in keyword_to_videos.items()
        }
        scored = score_keywords(score_input)
        keyword_scores = {key: keyword_score_dict_to_dto(key, value) for key, value in scored.items()}

        clusters = self._clusterer.cluster_keywords(list(keyword_scores.keys()), topic=scoped_topic)
        niche_scores = score_niches([c.model_dump() for c in clusters], scored)

        computed = DiscoveryComputeResult(
            scoped_topic=scoped_topic,
            keyword_to_videos=keyword_to_videos,
            keyword_scores=keyword_scores,
            clusters=clusters,
            niche_scores=niche_scores,
            videos_indexed=videos_indexed,
        )
        self._cache.set(cache_key, computed, ttl_seconds=600)
        return computed

    def _persist(
        self,
        request: NicheDiscoveryRequestDTO,
        computed: DiscoveryComputeResult,
    ) -> NicheDiscoveryResponseDTO:
        keyword_id_map: dict[str, int] = {}

        for keyword, score_dto in computed.keyword_scores.items():
            keyword_id = self._keyword_repo.upsert_keyword_metrics(
                topic=computed.scoped_topic,
                item=score_dto,
                country_code=request.country_code,
                status="pending",
            )
            keyword_id_map[keyword] = keyword_id
            self._video_repo.upsert_videos(
                keyword_id=keyword_id,
                videos=computed.keyword_to_videos.get(keyword, []),
            )

        intent_distributions: dict[str, dict[str, float]] = {}
        if self._semantic_enrichment is not None:
            intent_distributions = self._semantic_enrichment.persist_keyword_intents_and_trends(
                topic=computed.scoped_topic,
                country_code=request.country_code,
                keyword_id_map=keyword_id_map,
                keyword_scores=computed.keyword_scores,
            )

        self._niche_repo.clear_niches_for_topic(computed.scoped_topic)
        gold_candidates = 0
        for niche in computed.niche_scores:
            niche_id = self._niche_repo.upsert_niche(
                topic=computed.scoped_topic,
                name=niche.niche_name,
                score=niche.score,
                stability_score=niche.stability_index,
                competition_score=niche.competition_score,
                competition_index=niche.competition_index,
                gold_candidate=niche.is_gold_candidate,
                number_of_keywords=len(niche.keywords),
                country_code=request.country_code,
                status="pending",
            )
            keyword_ids = [keyword_id_map[item] for item in niche.keywords if item in keyword_id_map]
            self._niche_repo.map_keywords_to_niche(niche_id, keyword_ids)
            if self._semantic_enrichment is not None:
                self._semantic_enrichment.build_and_persist_niche_insights(
                    topic=computed.scoped_topic,
                    country_code=request.country_code,
                    niche_id=niche_id,
                    niche_name=niche.niche_name,
                    niche_keywords=list(niche.keywords),
                    keyword_to_videos=computed.keyword_to_videos,
                    intent_distributions=intent_distributions,
                    keyword_scores=computed.keyword_scores,
                )
            if niche.is_gold_candidate:
                gold_candidates += 1

        self._logger.info(
            "niche_discovery_completed",
            extra={
                "topic": computed.scoped_topic,
                "keywords_discovered": len(computed.keyword_scores),
                "videos_indexed": computed.videos_indexed,
                "niches_discovered": len(computed.niche_scores),
                "gold_candidates": gold_candidates,
            },
        )

        return NicheDiscoveryResponseDTO(
            topic=computed.scoped_topic,
            country_code=request.country_code,
            country_name=request.country_name,
            months_back=request.months_back,
            keywords_discovered=len(computed.keyword_scores),
            videos_indexed=computed.videos_indexed,
            niches_discovered=len(computed.niche_scores),
            gold_candidates=gold_candidates,
        )
