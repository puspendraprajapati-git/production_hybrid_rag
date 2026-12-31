from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any

from app.config import settings
from app.services.llm import (
    generate_answer,
    generate_gemini_answer,
    generate_groq_answer,
    stream_answer,
    stream_gemini_answer,
    stream_groq_answer,
)

# Map provider names to their async non-streaming and streaming handlers.
PROVIDER_HANDLERS: dict[str, Callable[[str], Awaitable[dict[str, Any]]]] = {
    "ollama": generate_answer,
    "groq": generate_groq_answer,
    "gemini": generate_gemini_answer,
}

STREAM_HANDLERS: dict[str, Callable[[str], AsyncIterator[str]]] = {
    "ollama": stream_answer,
    "groq": stream_groq_answer,
    "gemini": stream_gemini_answer,
}

UNIMPLEMENTED_PROVIDERS = {"openai", "anthropic"}


def _get_provider_name() -> str:
    """Return the normalized active LLM provider name."""
    return settings.LLM_PROVIDER.strip().lower()


async def route_llm(prompt: str) -> dict[str, Any]:
    """Dispatch the prompt to the LLM provider configured via `LLM_PROVIDER`."""
    provider = _get_provider_name()

    handler = PROVIDER_HANDLERS.get(provider)
    if handler is not None:
        return await handler(prompt)

    if provider in UNIMPLEMENTED_PROVIDERS:
        raise NotImplementedError(f"LLM provider '{provider}' is not implemented yet")

    supported = ", ".join(sorted(PROVIDER_HANDLERS))
    raise ValueError(f"Unknown LLM_PROVIDER '{provider}'. Supported: {supported}")


async def stream_route_llm(prompt: str) -> AsyncIterator[str]:
    """Stream response tokens from the LLM provider configured via `LLM_PROVIDER`."""
    provider = _get_provider_name()

    handler = STREAM_HANDLERS.get(provider)
    if handler is None:
        if provider in UNIMPLEMENTED_PROVIDERS:
            raise NotImplementedError(
                f"Streaming for LLM provider '{provider}' is not implemented yet"
            )
        supported = ", ".join(sorted(STREAM_HANDLERS))
        raise ValueError(f"Unknown LLM_PROVIDER '{provider}'. Supported: {supported}")

    async for token in handler(prompt):
        yield token
