"""
Advanced keyword miner for niche-oriented long-tail discovery.
"""

from __future__ import annotations

import json
import logging
import os
from itertools import product

from openai import OpenAI

from autokey.env import get_openai_api_key, load_project_env

logger = logging.getLogger(__name__)

KEYWORD_MODEL = os.getenv("AUTOKEY_KEYWORD_MODEL", "gpt-4o-mini")

INTENTS = [
    "for beginners",
    "for small spaces",
    "for elderly",
    "for students",
    "for specific use case",
]

CONSTRAINTS = [
    "under $50",
    "under $100",
    "low budget",
    "DIY",
    "quick",
    "simple",
]

USE_CASES = [
    "apartment setup",
    "rental-friendly setup",
    "first-time setup",
    "daily routine",
    "productivity workflow",
    "energy saving",
    "safety at home",
]


def _fallback_keywords(topic: str, min_count: int, max_count: int) -> list[str]:
    topic = topic.strip()
    generated: list[str] = []

    for intent, constraint, use_case in product(INTENTS, CONSTRAINTS, USE_CASES):
        generated.append(f"{topic} {intent} {constraint} {use_case}".strip())
        generated.append(f"{topic} {constraint} {intent}".strip())
        generated.append(f"{topic} {use_case} {constraint}".strip())

    unique = list(dict.fromkeys(generated))
    if len(unique) < min_count:
        # last-resort expansion with index tokens for diversity
        i = 1
        while len(unique) < min_count:
            unique.append(f"{topic} niche angle {i}")
            i += 1
    return unique[:max_count]


def _mine_with_llm(topic: str, country_name: str, min_count: int, max_count: int) -> list[str]:
    client = OpenAI(api_key=get_openai_api_key())
    prompt = (
        "Generate niche-oriented long-tail YouTube keywords.\n"
        f"Topic: {topic}\n"
        f"Target country/market: {country_name}\n"
        f"Return {min_count}-{max_count} unique keywords in JSON format: {{\"keywords\": [..]}}.\n"
        "Hard rules:\n"
        "- Use format: topic + intent + constraint.\n"
        "- Intents must cover: for beginners, for small spaces, for elderly, for students, specific use cases.\n"
        "- Constraints must include: under $X, low budget, DIY, quick, simple.\n"
        "- Focus on stable, practical, repeatable demand (not viral-only phrasing).\n"
        "- Keep keywords long-tail and monetizable.\n"
    )
    completion = client.chat.completions.create(
        model=KEYWORD_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a niche discovery keyword strategist. "
                    "Always output JSON object only."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    content = (completion.choices[0].message.content or "").strip()
    payload = json.loads(content)
    raw_keywords = payload.get("keywords") or []
    cleaned = [str(item).strip() for item in raw_keywords if str(item).strip()]
    unique = list(dict.fromkeys(cleaned))
    return unique[:max_count]


def mine_keywords(
    topic: str,
    *,
    country_name: str = "United States",
    min_count: int = 100,
    max_count: int = 300,
) -> list[str]:
    """
    Generate niche-oriented keyword space.

    Output size target: 100-300 keywords per topic.
    """
    clean_topic = (topic or "").strip()
    if not clean_topic:
        raise ValueError("topic is required")
    if min_count > max_count:
        raise ValueError("min_count must be <= max_count")

    load_project_env()
    api_key = get_openai_api_key()

    keywords: list[str]
    if api_key:
        try:
            keywords = _mine_with_llm(
                clean_topic,
                country_name=country_name,
                min_count=min_count,
                max_count=max_count,
            )
        except Exception as exc:
            logger.warning("LLM keyword mining failed, using fallback patterns: %s", exc)
            keywords = _fallback_keywords(clean_topic, min_count=min_count, max_count=max_count)
    else:
        keywords = _fallback_keywords(clean_topic, min_count=min_count, max_count=max_count)

    if len(keywords) < min_count:
        fallback = _fallback_keywords(clean_topic, min_count=min_count, max_count=max_count)
        keywords = list(dict.fromkeys([*keywords, *fallback]))
    return keywords[:max_count]
