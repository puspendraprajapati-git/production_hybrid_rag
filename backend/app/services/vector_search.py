from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database.models import Chunk
from app.services.embeddings import generate_embedding


def vector_search(db: Session, query: str) -> list[dict[str, Any]]:
    """Retrieve the top-K most semantically similar chunks using pgvector cosine distance."""
    query_vector = generate_embedding(query)

    # Compute cosine distance inside PostgreSQL and return it alongside each Chunk row.
    distance = Chunk.embedding.cosine_distance(query_vector).label("distance")

    statement = (
        select(Chunk, distance)
        .order_by(distance)
        .limit(settings.TOP_K_VECTOR)
    )

    rows = db.execute(statement).all()

    return [
        {
            "chunk_id": str(chunk.id),
            "document_id": str(chunk.document_id),
            "content": chunk.content,
            "page_number": chunk.page_number,
            "score": float(dist),
        }
        for chunk, dist in rows
    ]
