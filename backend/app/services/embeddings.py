from sentence_transformers import SentenceTransformer

from app.config import settings


model = SentenceTransformer(
    settings.EMBEDDING_MODEL,
    device="cpu"
)


def generate_embedding(text: str):

    embedding = model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def generate_embeddings(texts: list[str]):

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        batch_size=16
    )

    return embeddings.tolist()