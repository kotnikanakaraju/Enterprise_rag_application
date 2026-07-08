from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers
from app.embedder import embed_and_upsert_chunks, generate_embeddings

settings = get_settings()
logger = get_logger("embedding-service", settings.LOG_LEVEL)

app = FastAPI(title="Embedding Service", version="1.0.0")
register_exception_handlers(app)


class EmbedRequest(BaseModel):
    chunks: list[dict[str, Any]]


class EmbedTextRequest(BaseModel):
    texts: list[str]


@app.get("/health")
def health():
    return {"status": "ok", "service": "embedding-service"}


@app.post("/api/v1/embed")
def embed(payload: EmbedRequest):
    count = embed_and_upsert_chunks(payload.chunks)
    return {"upserted": count}


@app.post("/api/v1/embed/text")
def embed_text(payload: EmbedTextRequest):
    """Utility endpoint used by retrieval-service to embed a raw query string."""
    vectors = generate_embeddings(payload.texts)
    return {"vectors": vectors}
