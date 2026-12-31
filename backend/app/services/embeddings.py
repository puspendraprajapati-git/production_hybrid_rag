import math

import httpx

from app.config import settings

GEMINI_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
REQUEST_TIMEOUT_SECONDS = 60.0
BATCH_SIZE = 50


def _l2_normalize(vector: list[float]) -> list[float]:
    """Scale a vector to unit length so cosine distance behaves consistently."""
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0.0:
        return vector
    return [value / norm for value in vector]


def _require_gemini_key() -> str:
    """Return the configured Gemini API key or raise a clear configuration error."""
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is required for cloud embeddings")
    return settings.GEMINI_API_KEY


def generate_embedding(text: str) -> list[float]:
    """Generate a single normalized embedding via Gemini's free embeddings API."""
    api_key = _require_gemini_key()
    model = settings.GEMINI_EMBEDDING_MODEL
    url = f"{GEMINI_API_BASE_URL}/{model}:embedContent"

    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "model": f"models/{model}",
        "content": {"parts": [{"text": text}]},
        "outputDimensionality": settings.EMBEDDING_DIM,
    }

    with httpx.Client(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        response = client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    return _l2_normalize(data["embedding"]["values"])


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate normalized embeddings in batches via Gemini's batchEmbedContents API."""
    if not texts:
        return []

    api_key = _require_gemini_key()
    model = settings.GEMINI_EMBEDDING_MODEL
    url = f"{GEMINI_API_BASE_URL}/{model}:batchEmbedContents"
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }

    all_embeddings: list[list[float]] = []

    with httpx.Client(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        for start in range(0, len(texts), BATCH_SIZE):
            batch = texts[start : start + BATCH_SIZE]
            payload = {
                "requests": [
                    {
                        "model": f"models/{model}",
                        "content": {"parts": [{"text": text}]},
                        "outputDimensionality": settings.EMBEDDING_DIM,
                    }
                    for text in batch
                ]
            }
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

            for item in data["embeddings"]:
                all_embeddings.append(_l2_normalize(item["values"]))

    return all_embeddings


# ---------------------------------------------------------------------------
# Previous local SentenceTransformer implementation (kept for local GPU/CPU use)
# Uncomment below and remove the Gemini API functions above to switch back.
# ---------------------------------------------------------------------------
# from sentence_transformers import SentenceTransformer
#
# from app.config import settings
#
#
# model = SentenceTransformer(
#     settings.EMBEDDING_MODEL,
#     device="cpu"
# )
#
#
# def generate_embedding(text: str):
#     embedding = model.encode(
#         text,
#         normalize_embeddings=True
#     )
#     return embedding.tolist()
#
#
# def generate_embeddings(texts: list[str]):
#     embeddings = model.encode(
#         texts,
#         normalize_embeddings=True,
#         batch_size=16
#     )
#     return embeddings.tolist()
