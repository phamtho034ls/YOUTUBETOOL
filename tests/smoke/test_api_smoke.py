from __future__ import annotations

from fastapi.testclient import TestClient

from src.presentation.api.main import app


def test_health_live_smoke() -> None:
    client = TestClient(app)
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json().get("status") == "ok"


def test_metrics_endpoint_smoke() -> None:
    client = TestClient(app)
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "autokey_http_requests_total" in response.text
