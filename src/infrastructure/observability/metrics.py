from __future__ import annotations

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUEST_COUNT = Counter(
    "autokey_http_requests_total",
    "Total HTTP requests handled by API.",
    ["method", "path", "status"],
)

REQUEST_DURATION = Histogram(
    "autokey_http_request_duration_seconds",
    "HTTP request latency in seconds.",
    ["method", "path"],
)

DISCOVERY_RUN_COUNT = Counter(
    "autokey_discovery_runs_total",
    "Total number of discovery jobs requested through API.",
)

YOUTUBE_QUOTA_CONSUMED = Counter(
    "autokey_youtube_quota_units_total",
    "Total consumed YouTube API quota units.",
)


def render_metrics() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST
