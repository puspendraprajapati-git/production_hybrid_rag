from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application configuration loaded from environment variables and `.env`."""

    APP_NAME: str = "KnowledgeHub AI"
    DEBUG: bool = True

    # PostgreSQL + pgvector connection string (required).
    DATABASE_URL: str

    # Active LLM provider: "ollama" | "groq" | "gemini"
    LLM_PROVIDER: str = "ollama"

    # Local Ollama settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:1.5b"

    # Groq (OpenAI-compatible cloud API) settings
    GROQ_API_KEY: str | None = None
    GROQ_MODEL: str = "llama-3.1-8b-instant"

    # Google Gemini REST API settings
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-2.0-flash"

    # Reserved for future provider integrations
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None

    # Allowed browser origins (comma-separated) for CORS.
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Embedding model configuration (Gemini free API; 384 dims matches pgvector schema)
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMBEDDING_DIM: int = 384
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # Document chunking parameters (characters)
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 150

    # Retrieval funnel sizes: vector + BM25 -> RRF -> top-K reranked
    TOP_K_VECTOR: int = 10
    TOP_K_BM25: int = 10
    TOP_K_RERANK: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
