from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.metrics import request_metrics
from app.database.connection import get_db
from app.schemas.chat import ChatRequest
from app.services.rag import ask_question, encode_ndjson, stream_question

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("/ask")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Return a complete RAG answer with citations, token usage, and latency metrics."""
    result = await ask_question(db, request.question)
    request_metrics.append(result["metrics"])
    return result


@router.post("/stream")
async def chat_stream(request: ChatRequest, db: Session = Depends(get_db)):
    """Stream RAG sources and answer tokens incrementally as newline-delimited JSON."""

    async def event_generator():
        try:
            async for event in stream_question(db, request.question):
                if event["type"] == "done":
                    request_metrics.append(event["metrics"])
                yield encode_ndjson(event)
        except Exception as exc:
            yield encode_ndjson({"type": "error", "detail": str(exc)})

    return StreamingResponse(
        event_generator(),
        media_type="application/x-ndjson",
        headers={
            # Disable proxy/browser buffering so tokens appear immediately.
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
