from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers
from app.chunker import chunk_document

settings = get_settings()
logger = get_logger("chunking-service", settings.LOG_LEVEL)

app = FastAPI(title="Chunking Service", version="1.0.0")
register_exception_handlers(app)


class ChunkRequest(BaseModel):
    document_id: str
    tenant_id: str
    text: str
    metadata: dict[str, Any] = {}
    chunk_size: int | None = None
    chunk_overlap: int | None = None


@app.get("/health")
def health():
    return {"status": "ok", "service": "chunking-service"}


@app.post("/api/v1/chunk")
def chunk(payload: ChunkRequest):
    chunks = chunk_document(
        document_id=payload.document_id,
        tenant_id=payload.tenant_id,
        text=payload.text,
        metadata=payload.metadata,
        chunk_size=payload.chunk_size or settings.CHUNK_SIZE,
        chunk_overlap=payload.chunk_overlap or settings.CHUNK_OVERLAP,
    )
    logger.info(f"Chunked document {payload.document_id} into {len(chunks)} chunks")
    return {"document_id": payload.document_id, "chunks": [c.model_dump() for c in chunks]}
