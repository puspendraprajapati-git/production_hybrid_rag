from app.services.chunker import chunk_text


def test_chunk_text():

    text = "A" * 2000

    chunks = chunk_text(text)

    assert len(chunks) > 1


def test_chunk_not_empty():

    chunks = chunk_text("Hello RAG")

    assert len(chunks) == 1


def test_empty_text():

    chunks = chunk_text("")

    assert chunks == []