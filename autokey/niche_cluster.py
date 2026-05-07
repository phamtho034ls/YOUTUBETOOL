"""
Keyword clustering into micro-niches.
"""

from __future__ import annotations

import logging
import math
from collections import Counter
from dataclasses import dataclass

from openai import OpenAI

from autokey.env import get_openai_api_key, load_project_env

logger = logging.getLogger(__name__)

EMBEDDING_MODEL = "text-embedding-3-small"
NAME_MODEL = "gpt-4o-mini"
STOP_WORDS = {
    "for",
    "the",
    "with",
    "and",
    "under",
    "quick",
    "simple",
    "low",
    "budget",
    "diy",
    "topic",
    "use",
    "case",
}


@dataclass
class _ClusterState:
    keywords: list[str]
    centroid: list[float] | None


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _norm(a: list[float]) -> float:
    return math.sqrt(_dot(a, a))


def _cosine(a: list[float], b: list[float]) -> float:
    na = _norm(a)
    nb = _norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return _dot(a, b) / (na * nb)


def _avg_vectors(vectors: list[list[float]]) -> list[float]:
    if not vectors:
        return []
    dim = len(vectors[0])
    sums = [0.0] * dim
    for vec in vectors:
        for i in range(dim):
            sums[i] += vec[i]
    return [v / len(vectors) for v in sums]


def _embed_keywords(keywords: list[str]) -> dict[str, list[float]]:
    load_project_env()
    api_key = get_openai_api_key()
    if not api_key:
        return {}

    client = OpenAI(api_key=api_key)
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=keywords,
    )
    out: dict[str, list[float]] = {}
    for keyword, item in zip(keywords, response.data):
        out[keyword] = [float(v) for v in item.embedding]
    return out


def _tokenize(text: str) -> set[str]:
    parts = [p.strip().lower() for p in text.replace("-", " ").split()]
    return {p for p in parts if p and p not in STOP_WORDS}


def _jaccard(a: str, b: str) -> float:
    ta = _tokenize(a)
    tb = _tokenize(b)
    if not ta or not tb:
        return 0.0
    inter = len(ta.intersection(tb))
    union = len(ta.union(tb))
    return inter / union if union else 0.0


def _name_cluster_with_llm(topic: str, keywords: list[str]) -> str | None:
    load_project_env()
    api_key = get_openai_api_key()
    if not api_key:
        return None
    client = OpenAI(api_key=api_key)
    sample = keywords[:12]
    response = client.chat.completions.create(
        model=NAME_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You create concise niche names (2-5 words) for keyword clusters.",
            },
            {
                "role": "user",
                "content": (
                    f"Topic: {topic}\n"
                    f"Keywords: {sample}\n"
                    "Return only one niche name without punctuation."
                ),
            },
        ],
        temperature=0.2,
    )
    name = (response.choices[0].message.content or "").strip()
    return name or None


def _name_cluster_fallback(keywords: list[str]) -> str:
    tokens: Counter[str] = Counter()
    for keyword in keywords:
        for token in _tokenize(keyword):
            if len(token) > 2:
                tokens[token] += 1
    top = [token for token, _ in tokens.most_common(3)]
    if not top:
        return "General Opportunity"
    return " ".join(word.capitalize() for word in top)


def _cluster_with_embeddings(
    keywords: list[str],
    embeddings: dict[str, list[float]],
    threshold: float,
) -> list[list[str]]:
    clusters: list[_ClusterState] = []
    for keyword in keywords:
        vector = embeddings.get(keyword)
        if not vector:
            clusters.append(_ClusterState(keywords=[keyword], centroid=None))
            continue
        best_idx = -1
        best_sim = -1.0
        for idx, cluster in enumerate(clusters):
            if not cluster.centroid:
                continue
            sim = _cosine(vector, cluster.centroid)
            if sim > best_sim:
                best_idx = idx
                best_sim = sim
        if best_idx >= 0 and best_sim >= threshold:
            clusters[best_idx].keywords.append(keyword)
            vectors = [embeddings[k] for k in clusters[best_idx].keywords if k in embeddings]
            clusters[best_idx].centroid = _avg_vectors(vectors)
        else:
            clusters.append(_ClusterState(keywords=[keyword], centroid=vector))
    return [cluster.keywords for cluster in clusters]


def _cluster_with_jaccard(keywords: list[str], threshold: float) -> list[list[str]]:
    clusters: list[list[str]] = []
    for keyword in keywords:
        assigned = False
        for cluster in clusters:
            sims = [_jaccard(keyword, existing) for existing in cluster]
            if sims and max(sims) >= threshold:
                cluster.append(keyword)
                assigned = True
                break
        if not assigned:
            clusters.append([keyword])
    return clusters


def cluster_keywords(
    keywords: list[str],
    topic: str,
    *,
    embedding_threshold: float = 0.80,
    token_threshold: float = 0.35,
) -> list[dict[str, object]]:
    if not keywords:
        return []

    embeddings = {}
    try:
        embeddings = _embed_keywords(keywords)
    except Exception as exc:
        logger.warning("Embedding clustering disabled, using token fallback: %s", exc)

    if embeddings:
        clusters = _cluster_with_embeddings(keywords, embeddings, threshold=embedding_threshold)
    else:
        clusters = _cluster_with_jaccard(keywords, threshold=token_threshold)

    output: list[dict[str, object]] = []
    for cluster_keywords_list in clusters:
        if not cluster_keywords_list:
            continue
        niche_name = None
        try:
            niche_name = _name_cluster_with_llm(topic, cluster_keywords_list)
        except Exception as exc:
            logger.warning("Failed to summarize niche name with LLM: %s", exc)
        if not niche_name:
            niche_name = _name_cluster_fallback(cluster_keywords_list)
        output.append(
            {
                "niche_name": niche_name,
                "keywords": cluster_keywords_list,
            }
        )
    return output
