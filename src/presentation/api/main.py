from __future__ import annotations

import time

from fastapi import FastAPI, Query, Response
from fastapi.responses import JSONResponse

from src.application.dto.requests import ListNichesRequestDTO, NicheDiscoveryRequestDTO
from src.infrastructure.config.settings import get_settings
from src.infrastructure.di.container import build_container
from src.infrastructure.jobs.tasks import run_discovery_job
from src.infrastructure.observability.health import check_database, check_redis
from src.infrastructure.observability.metrics import (
    DISCOVERY_RUN_COUNT,
    REQUEST_COUNT,
    REQUEST_DURATION,
    render_metrics,
)
from src.infrastructure.observability.tracing import configure_tracing

settings = get_settings()
container = build_container()
app = FastAPI(title="AutoKey API", version="1.0.0")
configure_tracing(app, service_name=settings.otel_service_name, enabled=settings.otel_enabled)


@app.middleware("http")
async def metrics_middleware(request, call_next):  # type: ignore[no-untyped-def]
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    path = request.url.path
    method = request.method
    REQUEST_COUNT.labels(method=method, path=path, status=str(response.status_code)).inc()
    REQUEST_DURATION.labels(method=method, path=path).observe(elapsed)
    return response


@app.get("/health/live")
def live() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready")
def ready() -> JSONResponse:
    db = check_database(container.session_manager)
    redis = check_redis(settings.redis_url) if settings.cache_backend.lower() == "redis" else None
    checks = [db] if redis is None else [db, redis]
    ok = all(item.ok for item in checks)
    body = {
        "status": "ok" if ok else "degraded",
        "checks": {item.name: {"ok": item.ok, "details": item.details} for item in checks},
    }
    return JSONResponse(status_code=200 if ok else 503, content=body)


@app.get("/metrics")
def metrics() -> Response:
    payload, content_type = render_metrics()
    return Response(content=payload, media_type=content_type)


@app.get("/v1/quota")
def quota_status() -> dict[str, float | int]:
    snapshot = container.quota_manager.snapshot()
    return {
        "consumed": snapshot.consumed,
        "budget": snapshot.budget,
        "remaining": snapshot.remaining,
        "utilization_ratio": round(snapshot.utilization_ratio, 4),
    }


@app.post("/v1/discovery/run")
def run_discovery(request: NicheDiscoveryRequestDTO) -> dict:
    DISCOVERY_RUN_COUNT.inc()
    response = container.discovery_service.run(request)
    return response.model_dump()


@app.post("/v1/discovery/run-async")
def run_discovery_async(request: NicheDiscoveryRequestDTO) -> dict[str, str]:
    DISCOVERY_RUN_COUNT.inc()
    task = run_discovery_job.delay(request.model_dump())
    return {"job_id": task.id, "status": "queued"}


@app.get("/v1/jobs/{job_id}")
def get_job_status(job_id: str) -> dict:
    result = run_discovery_job.AsyncResult(job_id)
    body = {"job_id": job_id, "status": result.status}
    if result.successful():
        body["result"] = result.result
    elif result.failed():
        body["error"] = str(result.result)
    return body


@app.get("/v1/niches")
def list_niches(
    topic: str | None = None,
    country_code: str | None = None,
    lifecycle_stage: str | None = None,
    intents: list[str] | None = Query(default=None),
    min_ease_to_enter: float = 0.0,
    min_score: float = 0.0,
    min_stability: float = 0.0,
    max_competition: float = 1.0,
    order_by: str = "score",
) -> list[dict]:
    request = ListNichesRequestDTO(
        topic=topic,
        country_code=country_code,
        lifecycle_stage=lifecycle_stage,
        intents=intents or [],
        min_ease_to_enter=min_ease_to_enter,
        min_score=min_score,
        min_stability=min_stability,
        max_competition=max_competition,
        order_by=order_by,
    )
    return container.query_service.list_niches(request)


@app.get("/v1/topics")
def list_topics() -> list[str]:
    return container.query_service.list_topics()


@app.get("/v1/niches/{niche_id}/keywords")
def list_keywords_for_niche(niche_id: int) -> list[dict]:
    return container.query_service.list_keywords_for_niche(niche_id)


@app.get("/v1/keywords/{keyword_id}/videos")
def list_videos_for_keyword(keyword_id: int) -> list[dict]:
    return container.query_service.list_videos_for_keyword(keyword_id)


@app.get("/v1/niches/{niche_id}/explanation")
def get_niche_explanation(niche_id: int) -> dict:
    return container.query_service.get_niche_explanation(niche_id)


@app.post("/v1/niches/{niche_id}/status")
def update_niche_status(niche_id: int, payload: dict) -> dict[str, str]:
    status = str(payload.get("status", "pending"))
    container.query_service.update_niche_status(niche_id, status)
    return {"status": "ok"}


@app.post("/v1/videos/{video_row_id}/selected")
def set_video_selected(video_row_id: int, payload: dict) -> dict[str, str]:
    selected = bool(payload.get("selected", False))
    container.query_service.set_video_selected(video_row_id, selected)
    return {"status": "ok"}


@app.get("/v1/recommendations")
def list_recommendations(
    topic: str | None = None,
    country_code: str | None = None,
    limit: int = 5,
) -> dict:
    bundle = container.recommendation_service.build_bundle(topic=topic, country_code=country_code, limit=limit)
    return bundle.model_dump()
