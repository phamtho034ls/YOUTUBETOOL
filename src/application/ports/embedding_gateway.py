from __future__ import annotations

from typing import Protocol


class EmbeddingGateway(Protocol):
    def embed_texts(self, texts: list[str]) -> list[list[float]]: ...
