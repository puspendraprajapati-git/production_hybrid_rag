from typing import Any

from sentence_transformers import CrossEncoder

from app.config import settings

# Loaded once at module import so requests do not pay model startup cost.
reranker = CrossEncoder(settings.RERANKER_MODEL, device="cpu")


def rerank_results(
    query: str,
    results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Score (query, chunk) pairs with a cross-encoder and return the top-K chunks."""
    if not results:
        return []

    pairs = [(query, item["content"]) for item in results]
    scores = reranker.predict(pairs)

    # Copy each candidate dict to avoid mutating caller-owned structures.
    ranked = [
        {**item, "rerank_score": float(score)}
        for item, score in zip(results, scores)
    ]
    ranked.sort(key=lambda item: item["rerank_score"], reverse=True)

    return ranked[: settings.TOP_K_RERANK]
