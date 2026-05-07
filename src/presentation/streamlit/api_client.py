from __future__ import annotations

import time
from typing import Any

import requests

from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.infrastructure.config.settings import Settings, get_settings


class StreamlitApiClient:
    def __init__(
        self,
        base_url: str,
        timeout_seconds: float = 60.0,
        retry_attempts: int = 3,
        retry_backoff_seconds: float = 0.4,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = max(1.0, timeout_seconds)
        self._retry_attempts = max(1, retry_attempts)
        self._retry_backoff_seconds = max(0.05, retry_backoff_seconds)

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> "StreamlitApiClient":
        cfg = settings or get_settings()
        return cls(base_url=cfg.api_base_url)

    def run_discovery(self, request: NicheDiscoveryRequestDTO) -> dict[str, Any]:
        return self._post("/v1/discovery/run", request.model_dump())

    def get_live_health(self) -> dict[str, Any]:
        return self._get("/health/live")

    def get_ready_health(self) -> dict[str, Any]:
        return self._get("/health/ready")

    def list_topics(self) -> list[str]:
        return self._get("/v1/topics")

    def list_niches(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        payload = {key: value for key, value in params.items() if value is not None}
        return self._get("/v1/niches", params=payload)

    def list_keywords_for_niche(self, niche_id: int) -> list[dict[str, Any]]:
        return self._get(f"/v1/niches/{niche_id}/keywords")

    def list_videos_for_keyword(self, keyword_id: int) -> list[dict[str, Any]]:
        return self._get(f"/v1/keywords/{keyword_id}/videos")

    def get_niche_explanation(self, niche_id: int) -> dict[str, Any]:
        return self._get(f"/v1/niches/{niche_id}/explanation")

    def list_recommendations(self, *, topic: str | None, country_code: str | None, limit: int = 5) -> dict[str, Any]:
        params = {"topic": topic, "country_code": country_code, "limit": limit}
        return self._get("/v1/recommendations", params={k: v for k, v in params.items() if v is not None})

    def update_niche_status(self, niche_id: int, status: str) -> None:
        self._post(f"/v1/niches/{niche_id}/status", {"status": status})

    def set_video_selected(self, video_row_id: int, selected: bool) -> None:
        self._post(f"/v1/videos/{video_row_id}/selected", {"selected": selected})

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self._request("GET", path, params=params)

    def _post(self, path: str, payload: dict[str, Any]) -> Any:
        return self._request("POST", path, payload=payload)

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
    ) -> Any:
        last_error: Exception | None = None
        for attempt in range(1, self._retry_attempts + 1):
            try:
                response = requests.request(
                    method=method,
                    url=f"{self._base_url}{path}",
                    params=params,
                    json=payload,
                    timeout=self._timeout,
                )
                if response.status_code >= 500 and attempt < self._retry_attempts:
                    self._sleep_backoff(attempt)
                    continue
                self._raise_for_status(response)
                if not response.content:
                    return {}
                return response.json()
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_error = exc
                if attempt >= self._retry_attempts:
                    break
                self._sleep_backoff(attempt)
            except RuntimeError as exc:
                last_error = exc
                break

        if last_error is not None:
            raise last_error
        raise RuntimeError("API request failed with unknown error")

    def _sleep_backoff(self, attempt: int) -> None:
        sleep_seconds = self._retry_backoff_seconds * (2 ** (attempt - 1))
        time.sleep(min(2.0, sleep_seconds))

    @staticmethod
    def _raise_for_status(response: requests.Response) -> None:
        try:
            response.raise_for_status()
        except requests.HTTPError as exc:
            detail = response.text.strip()
            raise RuntimeError(f"API request failed: {response.status_code} {detail}") from exc
