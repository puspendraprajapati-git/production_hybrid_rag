from typing import Any

from sqlalchemy.orm import Session

from app.services.bm25_search import bm25_search
from app.services.vector_search import vector_search


def reciprocal_rank_fusion(
    vector_results: list[dict[str, Any]],
    bm25_results: list[dict[str, Any]],
    k: int = 60,
) -> list[dict[str, Any]]:
    """Merge dense and keyword rankings using Reciprocal Rank Fusion (RRF).

    RRF rewards chunks that rank well in either (or both) retrievers without
    needing to normalize incomparable raw cosine distance and BM25 scores.
    """
    rrf_scores: dict[str, float] = {}
    documents: dict[str, dict[str, Any]] = {}

    for ranking in (vector_results, bm25_results):
        for rank, item in enumerate(ranking, start=1):
            chunk_id = item["chunk_id"]
            rrf_scores[chunk_id] = rrf_scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
            documents.setdefault(chunk_id, item)

    ranked_ids = sorted(rrf_scores, key=rrf_scores.get, reverse=True)

    return [
        {**documents[chunk_id], "rrf_score": rrf_scores[chunk_id]}
        for chunk_id in ranked_ids
    ]


def hybrid_search(db: Session, query: str) -> list[dict[str, Any]]:
    """Run vector and BM25 search and fuse their rankings with RRF."""
    vector_results = vector_search(db, query)
    bm25_results = bm25_search(db, query)
    return reciprocal_rank_fusion(vector_results, bm25_results)
