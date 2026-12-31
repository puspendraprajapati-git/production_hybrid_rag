import json
from collections.abc import AsyncIterator
from typing import Any

import httpx

from app.config import settings

REQUEST_TIMEOUT_SECONDS = 180.0
GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
GEMINI_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


def _build_llm_response(
    answer: str,
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
    total_duration: int = 0,
    load_duration: int = 0,
) -> dict[str, Any]:
    """Normalize provider-specific payloads into one consistent internal shape."""
    return {
        "answer": answer,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_duration": total_duration,
        "load_duration": load_duration,
    }


async def stream_answer(prompt: str) -> AsyncIterator[str]:
    """Stream tokens incrementally from the local Ollama chat endpoint."""
    url = f"{settings.OLLAMA_BASE_URL}/api/chat"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        async with client.stream("POST", url, json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line:
                    continue
                data = json.loads(line)
                content = data.get("message", {}).get("content", "")
                if content:
                    yield content


async def generate_answer(prompt: str) -> dict[str, Any]:
    """Generate a complete response from local Ollama (non-streaming)."""
    url = f"{settings.OLLAMA_BASE_URL}/api/chat"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        data = response.json()

    return _build_llm_response(
        answer=data["message"]["content"],
        prompt_tokens=data.get("prompt_eval_count", 0),
        completion_tokens=data.get("eval_count", 0),
        total_duration=data.get("total_duration", 0),
        load_duration=data.get("load_duration", 0),
    )


async def generate_groq_answer(prompt: str) -> dict[str, Any]:
    """Generate a complete response using Groq's OpenAI-compatible chat API."""
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set in environment")

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        response = await client.post(GROQ_CHAT_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    usage = data.get("usage", {})
    return _build_llm_response(
        answer=data["choices"][0]["message"]["content"],
        prompt_tokens=usage.get("prompt_tokens", 0),
        completion_tokens=usage.get("completion_tokens", 0),
    )


async def generate_gemini_answer(prompt: str) -> dict[str, Any]:
    """Generate a complete response using Google's Gemini REST API."""
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in environment")

    url = f"{GEMINI_API_BASE_URL}/{settings.GEMINI_MODEL}:generateContent"
    headers = {
        "x-goog-api-key": settings.GEMINI_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        raise ValueError("Gemini returned no candidates in response")

    # Gemini splits output into content parts; join them into a single answer string.
    parts = candidates[0].get("content", {}).get("parts", [])
    answer = "".join(part.get("text", "") for part in parts)
    usage = data.get("usageMetadata", {})

    return _build_llm_response(
        answer=answer,
        prompt_tokens=usage.get("promptTokenCount", 0),
        completion_tokens=usage.get("candidatesTokenCount", 0),
    )


async def stream_groq_answer(prompt: str) -> AsyncIterator[str]:
    """Stream text deltas from Groq's OpenAI-compatible SSE endpoint."""
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not set in environment")

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        async with client.stream(
            "POST", GROQ_CHAT_URL, headers=headers, json=payload
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line or not line.startswith("data: "):
                    continue
                raw = line[6:].strip()
                if raw == "[DONE]":
                    break
                data = json.loads(raw)
                choices = data.get("choices", [])
                if not choices:
                    continue
                content = choices[0].get("delta", {}).get("content", "")
                if content:
                    yield content


async def stream_gemini_answer(prompt: str) -> AsyncIterator[str]:
    """Stream text chunks from Google's Gemini SSE endpoint."""
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in environment")

    url = (
        f"{GEMINI_API_BASE_URL}/{settings.GEMINI_MODEL}:streamGenerateContent"
        "?alt=sse"
    )
    headers = {
        "x-goog-api-key": settings.GEMINI_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        async with client.stream(
            "POST", url, headers=headers, json=payload
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line or not line.startswith("data: "):
                    continue
                raw = line[6:].strip()
                if not raw:
                    continue
                data = json.loads(raw)
                candidates = data.get("candidates", [])
                if not candidates:
                    continue
                parts = candidates[0].get("content", {}).get("parts", [])
                text = "".join(part.get("text", "") for part in parts)
                if text:
                    yield text
