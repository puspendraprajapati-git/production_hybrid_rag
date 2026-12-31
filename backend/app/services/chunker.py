from app.config import settings


def chunk_text(text: str):

    chunk_size = settings.CHUNK_SIZE
    overlap = settings.CHUNK_OVERLAP

    if overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size"
        )

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def chunk_pages(pages: list[dict]):

    results = []

    chunk_index = 0

    for page in pages:

        page_chunks = chunk_text(page["content"])

        for content in page_chunks:

            results.append({
                "content": content,
                "page_number": page["page_number"],
                "chunk_index": chunk_index
            })

            chunk_index += 1

    return results