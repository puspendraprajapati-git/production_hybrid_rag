import re
from typing import Any

from rank_bm25 import BM25Okapi
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database.models import Chunk

TOKEN_PATTERN = re.compile(r"\b\w+\b")


def tokenize(text: str) -> list[str]:
    """Lowercase and split text into alphanumeric word tokens for BM25 matching."""
    return TOKEN_PATTERN.findall(text.lower())


def bm25_search(db: Session, query: str) -> list[dict[str, Any]]:
    """Retrieve top-K keyword-matching chunks using BM25 over stored chunk text."""
    chunks = db.execute(select(Chunk)).scalars().all()
    if not chunks:
        return []

    corpus = [tokenize(chunk.content) for chunk in chunks]
    bm25 = BM25Okapi(corpus)

    scores = bm25.get_scores(tokenize(query))

    # Pair each chunk with its BM25 score and sort from highest to lowest relevance.
    ranked = sorted(
        zip(chunks, scores),
        key=lambda item: item[1],
        reverse=True,
    )

    return [
        {
            "chunk_id": str(chunk.id),
            "document_id": str(chunk.document_id),
            "content": chunk.content,
            "page_number": chunk.page_number,
            "score": float(score),
        }
        for chunk, score in ranked[: settings.TOP_K_BM25]
    ]
