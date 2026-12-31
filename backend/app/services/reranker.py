from typing import Any

from app.config import settings


def rerank_results(
    query: str,
    results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Lightweight cloud-safe reranker ordered by Reciprocal Rank Fusion score.

    Avoids loading a local PyTorch CrossEncoder so the API fits comfortably
    inside free-tier 512 MB RAM cloud instances (e.g., Render Free).
    """
    if not results:
        return []

    ranked = [
        {**item, "rerank_score": float(item.get("rrf_score", item.get("score", 0.0)))}
        for item in results
    ]
    ranked.sort(key=lambda item: item["rerank_score"], reverse=True)

    return ranked[: settings.TOP_K_RERANK]


# ---------------------------------------------------------------------------
# Previous local CrossEncoder reranker (kept for local GPU/CPU use)
# Uncomment below and remove the RRF-based rerank_results above to switch back.
# ---------------------------------------------------------------------------
# from sentence_transformers import CrossEncoder
#
# from app.config import settings
#
# # Loaded once at module import so requests do not pay model startup cost.
# reranker = CrossEncoder(settings.RERANKER_MODEL, device="cpu")
#
#
# def rerank_results(
#     query: str,
#     results: list[dict[str, Any]],
# ) -> list[dict[str, Any]]:
#     """Score (query, chunk) pairs with a cross-encoder and return the top-K chunks."""
#     if not results:
#         return []
#
#     pairs = [(query, item["content"]) for item in results]
#     scores = reranker.predict(pairs)
#
#     # Copy each candidate dict to avoid mutating caller-owned structures.
#     ranked = [
#         {**item, "rerank_score": float(score)}
#         for item, score in zip(results, scores)
#     ]
#     ranked.sort(key=lambda item: item["rerank_score"], reverse=True)
#
#     return ranked[: settings.TOP_K_RERANK]
