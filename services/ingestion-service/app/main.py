import os
import uuid
import httpx
from fastapi import FastAPI, UploadFile, Form, BackgroundTasks
from pathlib import Path

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers
from common.models import IngestionResponse
from app.parser import extract_text

settings = get_settings()
logger = get_logger("ingestion-service", settings.LOG_LEVEL)

app = FastAPI(title="Ingestion Service", version="1.0.0")
register_exception_handlers(app)

# In-memory status tracker (swap for Redis/Postgres in production)
_DOCUMENT_STATUS: dict[str, dict] = {}

Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)


@app.get("/health")
def health():
    return {"status": "ok", "service": "ingestion-service"}


async def _process_pipeline(document_id: str, tenant_id: str, file_path: str, metadata: dict):
    try:
        text = extract_text(file_path)
        _DOCUMENT_STATUS[document_id]["status"] = "chunking"

        async with httpx.AsyncClient(timeout=120.0) as client:
            chunk_resp = await client.post(
                f"{settings.CHUNKING_SERVICE_URL}/api/v1/chunk",
                json={
                    "document_id": document_id,
                    "tenant_id": tenant_id,
                    "text": text,
                    "metadata": metadata,
                },
            )
            chunk_resp.raise_for_status()
            chunks = chunk_resp.json()["chunks"]

            _DOCUMENT_STATUS[document_id]["status"] = "embedding"
            embed_resp = await client.post(
                f"{settings.EMBEDDING_SERVICE_URL}/api/v1/embed",
                json={"chunks": chunks},
            )
            embed_resp.raise_for_status()

        _DOCUMENT_STATUS[document_id].update(
            {"status": "completed", "chunks_created": len(chunks)}
        )
        logger.info(f"Document {document_id} ingested successfully ({len(chunks)} chunks)")

    except Exception as e:
        logger.error(f"Ingestion pipeline failed for {document_id}: {e}")
        _DOCUMENT_STATUS[document_id].update({"status": "failed", "error": str(e)})


@app.post("/api/v1/ingest", response_model=IngestionResponse)
async def ingest(
    background_tasks: BackgroundTasks,
    file: UploadFile,
    tenant_id: str = Form(...),
    document_id: str | None = Form(default=None),
):
    document_id = document_id or str(uuid.uuid4())
    file_path = os.path.join(settings.UPLOAD_DIR, f"{document_id}_{file.filename}")

    with open(file_path, "wb") as f:
        f.write(await file.read())

    _DOCUMENT_STATUS[document_id] = {"status": "queued", "filename": file.filename}
    metadata = {"filename": file.filename, "tenant_id": tenant_id}

    background_tasks.add_task(_process_pipeline, document_id, tenant_id, file_path, metadata)
    logger.info(f"Queued document {document_id} ({file.filename}) for tenant {tenant_id}")

    return IngestionResponse(document_id=document_id, status="queued")


@app.get("/api/v1/documents/{document_id}/status")
def document_status(document_id: str):
    return _DOCUMENT_STATUS.get(document_id, {"status": "not_found"})
