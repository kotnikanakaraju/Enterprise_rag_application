"""Embeds an incoming query and retrieves the top-k most relevant chunks from Pinecone."""
import httpx

from common.config import get_settings
from common.logger import get_logger
from common.pinecone_client import PineconeClient
from common.models import RetrievalResult

settings = get_settings()
logger = get_logger("retrieval-service", settings.LOG_LEVEL)


async def _embed_query(query: str) -> list[float]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            f"{settings.EMBEDDING_SERVICE_URL}/api/v1/embed/text", json={"texts": [query]}
        )
        resp.raise_for_status()
        return resp.json()["vectors"][0]


async def retrieve(
    query: str, tenant_id: str, top_k: int = 5, filters: dict | None = None
) -> list[RetrievalResult]:
    query_vector = await _embed_query(query)
    pinecone_client = PineconeClient.get_instance()

    matches = pinecone_client.query(
        vector=query_vector,
        top_k=top_k,
        tenant_id=tenant_id,
        filters=filters,
        namespace=tenant_id,
    )

    results = [
        RetrievalResult(
            chunk_id=match["id"],
            document_id=match["metadata"].get("document_id", ""),
            text=match["metadata"].get("text", ""),
            score=match["score"],
            metadata=match["metadata"],
        )
        for match in matches
    ]
    logger.info(f"Retrieved {len(results)} chunks for tenant={tenant_id}")
    return results
