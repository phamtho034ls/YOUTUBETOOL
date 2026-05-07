from __future__ import annotations

from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.infrastructure.di.container import build_container
from src.infrastructure.jobs.celery_app import celery_app


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_jitter=True,
    retry_kwargs={"max_retries": 5},
    queue="autokey.retry",
)
def run_discovery_job(self, payload: dict) -> dict:  # type: ignore[no-untyped-def]
    container = build_container()
    request = NicheDiscoveryRequestDTO.model_validate(payload)
    result = container.discovery_service.run(request)
    return result.model_dump()
