from __future__ import annotations

from dataclasses import dataclass

from src.application.services.niche_discovery_service import NicheDiscoveryService
from src.application.services.niche_query_service import NicheQueryService
from src.application.services.recommendation_engine_service import RecommendationEngineService
from src.infrastructure.caching.embedding_cache import EmbeddingCacheGateway
from src.infrastructure.caching.memory_cache import InMemoryTTLCache
from src.infrastructure.caching.redis_cache import RedisCache
from src.infrastructure.clients.youtube_client import RetryYouTubeClient
from src.infrastructure.clients.youtube_quota_manager import YouTubeQuotaManager
from src.infrastructure.config.settings import get_settings
from src.infrastructure.gateways.clustering_gateway_openai import ClusteringGatewayOpenAI
from src.infrastructure.gateways.embedding_gateway_openai import EmbeddingGatewayOpenAI
from src.infrastructure.gateways.keyword_miner_openai import KeywordMinerOpenAIGateway
from src.infrastructure.gateways.youtube_analyzer_gateway import YouTubeAnalyzerGateway
from src.infrastructure.logging.logger import configure_logging
from src.infrastructure.persistence.sqlalchemy.database import SessionManager
from src.infrastructure.persistence.sqlalchemy.repositories.keyword_sqlalchemy_repo import (
    KeywordSQLAlchemyRepository,
)
from src.infrastructure.persistence.sqlalchemy.repositories.niche_sqlalchemy_repo import NicheSQLAlchemyRepository
from src.infrastructure.persistence.sqlalchemy.repositories.semantic_insight_sqlalchemy_repo import (
    SemanticInsightSQLAlchemyRepository,
)
from src.infrastructure.persistence.sqlalchemy.repositories.video_sqlalchemy_repo import VideoSQLAlchemyRepository
from src.infrastructure.persistence.sqlalchemy.repositories.recommendation_data_sqlalchemy_repo import (
    RecommendationDataSQLAlchemyRepository,
)


@dataclass(slots=True)
class ServiceContainer:
    discovery_service: NicheDiscoveryService
    query_service: NicheQueryService
    recommendation_service: RecommendationEngineService
    session_manager: SessionManager
    quota_manager: YouTubeQuotaManager


def build_container() -> ServiceContainer:
    settings = get_settings()
    configure_logging(settings.log_level)
    session_manager = SessionManager(settings)
    session_manager.bootstrap_schema()

    retry_client = RetryYouTubeClient(
        attempts=settings.youtube_retry_attempts,
        base_seconds=settings.youtube_retry_base_seconds,
    )
    cache = InMemoryTTLCache() if settings.cache_backend.lower() == "memory" else RedisCache(settings.redis_url)
    keyword_repo = KeywordSQLAlchemyRepository(session_manager)
    video_repo = VideoSQLAlchemyRepository(session_manager)
    niche_repo = NicheSQLAlchemyRepository(session_manager)
    semantic_repo = SemanticInsightSQLAlchemyRepository(session_manager)
    embedding_gateway = EmbeddingCacheGateway(
        inner_gateway=EmbeddingGatewayOpenAI(),
        cache=cache,
        ttl_seconds=max(300, settings.cache_ttl_seconds),
    )
    quota_manager = YouTubeQuotaManager(
        daily_budget=settings.youtube_daily_quota,
        warning_ratio=settings.youtube_quota_warn_ratio,
    )

    discovery_service = NicheDiscoveryService(
        miner=KeywordMinerOpenAIGateway(),
        youtube=YouTubeAnalyzerGateway(retry_client=retry_client, quota_manager=quota_manager),
        clusterer=ClusteringGatewayOpenAI(),
        keyword_repo=keyword_repo,
        video_repo=video_repo,
        niche_repo=niche_repo,
        cache=cache,
        embedding_gateway=embedding_gateway,
        semantic_insight_repo=semantic_repo,
    )
    query_service = NicheQueryService(
        niche_repo=niche_repo,
        keyword_repo=keyword_repo,
        video_repo=video_repo,
        semantic_repo=semantic_repo,
    )
    recommendation_repo = RecommendationDataSQLAlchemyRepository(session_manager)
    recommendation_service = RecommendationEngineService(
        recommendation_repo,
        profile=settings.recommendation_profile,
    )
    return ServiceContainer(
        discovery_service=discovery_service,
        query_service=query_service,
        recommendation_service=recommendation_service,
        session_manager=session_manager,
        quota_manager=quota_manager,
    )
