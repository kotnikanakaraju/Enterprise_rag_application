from fastapi import FastAPI

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers
from common.models import RetrievalQuery, RetrievalResponse
from app.retriever import retrieve

settings = get_settings()
logger = get_logger("retrieval-service", settings.LOG_LEVEL)

app = FastAPI(title="Retrieval Service", version="1.0.0")
register_exception_handlers(app)


@app.get("/health")
def health():
    return {"status": "ok", "service": "retrieval-service"}


@app.post("/api/v1/retrieve", response_model=RetrievalResponse)
async def retrieve_chunks(payload: RetrievalQuery):
    results = await retrieve(
        query=payload.query,
        tenant_id=payload.tenant_id,
        top_k=payload.top_k or settings.RETRIEVAL_TOP_K,
        filters=payload.filters,
    )
    return RetrievalResponse(query=payload.query, results=results)
