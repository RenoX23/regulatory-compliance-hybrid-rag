"""Optional reranking for the experimental official-source search."""

import math
from typing import Any

RERANKER_MODEL = "BAAI/bge-reranker-base"
RERANKER_REVISION = "2cfc18c9415c912f9d8155881c133215df768a70"


def rerank_passages(query: str, passages: list[dict[str, Any]], model: Any, top_k: int) -> list[dict[str, Any]]:
    """Rank candidate passages with a cross-encoder without claiming confidence."""
    if not passages:
        return []
    scores = model.predict([[query, passage["text"]] for passage in passages], show_progress_bar=False)
    if len(scores) != len(passages):
        raise ValueError("Reranker did not return one score per passage")
    if not all(math.isfinite(float(score)) for score in scores):
        raise ValueError("Reranker returned a non-finite score")
    order = sorted(range(len(passages)), key=lambda index: float(scores[index]), reverse=True)
    return [passages[index] for index in order[:top_k]]
