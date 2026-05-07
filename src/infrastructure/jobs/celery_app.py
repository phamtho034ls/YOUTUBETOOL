from __future__ import annotations

from celery import Celery

from src.infrastructure.config.settings import get_settings

settings = get_settings()

celery_app = Celery(
    "autokey-worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_default_queue="autokey.default",
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_routes={
        "src.infrastructure.jobs.tasks.run_discovery_job": {"queue": "autokey.discovery"},
    },
)
