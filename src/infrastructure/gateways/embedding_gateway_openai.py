from __future__ import annotations

import hashlib
import random

from openai import OpenAI

from src.infrastructure.config.settings import get_settings
from src.infrastructure.errors import ExternalApiError


class EmbeddingGatewayOpenAI:
    def __init__(self, model: str = "text-embedding-3-small") -> None:
        settings = get_settings()
        self._model = model
        self._api_key = settings.openai_api_key.strip()

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if not self._api_key:
            return [self._deterministic_vector(text) for text in texts]
        try:
            client = OpenAI(api_key=self._api_key)
            response = client.embeddings.create(model=self._model, input=texts)
            return [[float(value) for value in item.embedding] for item in response.data]
        except Exception as exc:
            fallback = [self._deterministic_vector(text) for text in texts]
            if fallback:
                return fallback
            raise ExternalApiError(str(exc)) from exc

    @staticmethod
    def _deterministic_vector(text: str, dim: int = 64) -> list[float]:
        seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)
        rng = random.Random(seed)
        return [rng.uniform(-1.0, 1.0) for _ in range(dim)]
