from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.chat import router as chat_router
from app.api.documents import router as document_router
from app.api.metrics import router as metrics_router
from app.config import settings
from app.database.connection import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup database initialization before the server accepts requests."""
    # Ensure pgvector is enabled before SQLAlchemy attempts to create VECTOR columns.
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

    # Development convenience: create missing tables automatically on boot.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

# Parse comma-separated origins from CORS_ORIGINS env var so deployments need no code edits.
allowed_origins = [
    origin.strip()
    for origin in settings.CORS_ORIGINS.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register feature routers after `app` is instantiated.
app.include_router(document_router)
app.include_router(chat_router)
app.include_router(metrics_router)


@app.get("/")
def home() -> dict[str, str]:
    """Basic root endpoint confirming the API is reachable."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "status": "running",
    }


@app.get("/health")
def health() -> dict[str, str]:
    """Lightweight liveness probe for container orchestrators and uptime checks."""
    return {"status": "healthy"}
