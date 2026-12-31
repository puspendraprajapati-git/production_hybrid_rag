from pathlib import Path

from sqlalchemy.orm import Session

from app.database.models import Document, Chunk

from app.services.parser import parse_file
from app.services.chunker import chunk_pages
from app.services.embeddings import generate_embeddings


def ingest_document(
    file_path: str,
    db: Session
):

    path = Path(file_path)

    # 1. Parse document
    pages = parse_file(file_path)

    # 2. Generate chunks
    chunks = chunk_pages(pages)

    if not chunks:
        raise ValueError("No extractable text found")

    # 3. Generate embeddings
    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    vectors = generate_embeddings(texts)

    # 4. Create document record
    document = Document(
        filename=path.name,
        file_type=path.suffix.lower()
    )

    db.add(document)
    db.flush()

    # 5. Store chunks
    for chunk, vector in zip(chunks, vectors):

        db_chunk = Chunk(
            document_id=document.id,
            content=chunk["content"],
            page_number=chunk["page_number"],
            chunk_index=chunk["chunk_index"],
            embedding=vector
        )

        db.add(db_chunk)

    db.commit()
    db.refresh(document)

    return {
        "document_id": str(document.id),
        "filename": document.filename,
        "total_chunks": len(chunks)
    }