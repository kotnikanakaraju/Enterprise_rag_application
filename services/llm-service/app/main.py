from fastapi import FastAPI

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers
from common.models import RAGQueryRequest, RAGQueryResponse
from app.rag_chain import generate_rag_answer

settings = get_settings()
logger = get_logger("llm-service", settings.LOG_LEVEL)

app = FastAPI(title="LLM Service", version="1.0.0")
register_exception_handlers(app)


@app.get("/health")
def health():
    return {"status": "ok", "service": "llm-service"}


@app.post("/api/v1/rag/query", response_model=RAGQueryResponse)
async def rag_query(payload: RAGQueryRequest):
    answer, sources = await generate_rag_answer(
        tenant_id=payload.tenant_id,
        query=payload.query,
        top_k=payload.top_k or settings.RETRIEVAL_TOP_K,
        filters=payload.filters,
    )
    logger.info(f"Generated RAG answer for tenant={payload.tenant_id}")
    return RAGQueryResponse(answer=answer, sources=sources, conversation_id=payload.conversation_id)
