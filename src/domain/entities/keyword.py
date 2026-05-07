from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Keyword:
    topic: str
    value: str
