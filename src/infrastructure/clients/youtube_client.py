from __future__ import annotations

import random
import time
from typing import Any, Callable

from src.infrastructure.errors import ExternalApiError, TransientApiError


class RetryYouTubeClient:
    def __init__(self, *, attempts: int = 5, base_seconds: float = 1.0) -> None:
        self._attempts = max(1, attempts)
        self._base_seconds = max(0.1, base_seconds)

    def run(self, operation: Callable[[], Any]) -> Any:
        last_exc: Exception | None = None
        for attempt in range(1, self._attempts + 1):
            try:
                return operation()
            except Exception as exc:
                last_exc = exc
                if not self._is_retryable(exc) or attempt >= self._attempts:
                    break
                sleep_for = self._base_seconds * (2 ** (attempt - 1)) + random.uniform(0.0, 0.4)
                time.sleep(sleep_for)
        if last_exc is None:
            raise ExternalApiError("YouTube API operation failed")
        if self._is_retryable(last_exc):
            raise TransientApiError(str(last_exc)) from last_exc
        raise ExternalApiError(str(last_exc)) from last_exc

    @staticmethod
    def _is_retryable(exc: Exception) -> bool:
        message = str(exc).lower()
        return any(token in message for token in ("429", "500", "503", "timeout", "temporar"))
