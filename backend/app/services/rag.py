import json
import time
from collections.abc import AsyncIterator
from typing import Any

from sqlalchemy.orm import Session

from app.services.hybrid_search import hybrid_search
from app.services.model_router import route_llm, stream_route_llm
from app.services.reranker import rerank_results


def build_context(results: list[dict[str, Any]]) -> str:
    """Format reranked chunks into numbered source blocks for grounded citation."""
    sections = []
    for index, item in enumerate(results, start=1):
        sections.append(
            f"SOURCE [{index}]\n"
            f"Document ID: {item['document_id']}\n"
            f"Chunk ID: {item['chunk_id']}\n"
            f"Page: {item['page_number']}\n\n"
            f"Content:\n{item['content']}\n"
        )
    return "\n".join(sections)


def build_prompt(question: str, context: str) -> str:
    """Build the grounded RAG prompt instructing the LLM to cite retrieved sources."""
    return (
        "You are KnowledgeHub AI, a document-based assistant.\n\n"
        "Answer the question using ONLY the provided context.\n\n"
        "Rules:\n"
        "1. Do not invent information.\n"
        "2. If the answer is not available in the context, say so clearly.\n"
        "3. Provide citations using [1], [2], etc.\n"
        "4. Cite the source supporting each important claim.\n"
        "5. Keep the answer clear, concise, and useful.\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"QUESTION:\n{question}\n\n"
        "ANSWER:\n"
    )


def _format_sources(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Convert internal reranked chunk dicts into the API citation format."""
    return [
        {
            "citation_number": index,
            "document_id": item["document_id"],
            "chunk_id": item["chunk_id"],
            "page_number": item["page_number"],
            "content": item["content"],
            "rerank_score": item["rerank_score"],
        }
        for index, item in enumerate(results, start=1)
    ]


async def ask_question(db: Session, question: str) -> dict[str, Any]:
    """Run the full RAG pipeline: hybrid search -> rerank -> prompt -> LLM answer."""
    request_start = time.perf_counter()

    # 1. Retrieve candidate chunks via dense vector + BM25, then cross-encoder rerank.
    retrieval_start = time.perf_counter()
    candidates = hybrid_search(db, question)
    results = rerank_results(question, candidates)
    retrieval_latency_ms = (time.perf_counter() - retrieval_start) * 1000

    # 2. Construct grounded context and prompt with numbered citations.
    context = build_context(results)
    prompt = build_prompt(question, context)

    # 3. Call the active LLM provider configured in `LLM_PROVIDER`.
    llm_start = time.perf_counter()
    llm_result = await route_llm(prompt)
    llm_latency_ms = (time.perf_counter() - llm_start) * 1000

    total_latency_ms = (time.perf_counter() - request_start) * 1000

    return {
        "answer": llm_result["answer"],
        "sources": _format_sources(results),
        "usage": {
            "prompt_tokens": llm_result["prompt_tokens"],
            "completion_tokens": llm_result["completion_tokens"],
        },
        "metrics": {
            "retrieval_latency_ms": round(retrieval_latency_ms, 2),
            "llm_latency_ms": round(llm_latency_ms, 2),
            "total_latency_ms": round(total_latency_ms, 2),
        },
    }


async def stream_question(
    db: Session,
    question: str,
) -> AsyncIterator[dict[str, Any]]:
    """Run RAG with token streaming, yielding structured event dicts.

    Event sequence: `sources` -> zero or more `token` events -> `done`.
    """
    request_start = time.perf_counter()

    # 1. Retrieve and rerank first so sources can be shown before the LLM finishes.
    retrieval_start = time.perf_counter()
    candidates = hybrid_search(db, question)
    results = rerank_results(question, candidates)
    retrieval_latency_ms = (time.perf_counter() - retrieval_start) * 1000

    yield {
        "type": "sources",
        "sources": _format_sources(results),
    }

    # 2. Build prompt and stream answer tokens incrementally.
    context = build_context(results)
    prompt = build_prompt(question, context)

    llm_start = time.perf_counter()
    async for token in stream_route_llm(prompt):
        yield {
            "type": "token",
            "content": token,
        }
    llm_latency_ms = (time.perf_counter() - llm_start) * 1000
    total_latency_ms = (time.perf_counter() - request_start) * 1000

    yield {
        "type": "done",
        "metrics": {
            "retrieval_latency_ms": round(retrieval_latency_ms, 2),
            "llm_latency_ms": round(llm_latency_ms, 2),
            "total_latency_ms": round(total_latency_ms, 2),
        },
    }


def encode_ndjson(event: dict[str, Any]) -> str:
    """Serialize a stream event dict as a single newline-delimited JSON line."""
    return f"{json.dumps(event)}\n"
