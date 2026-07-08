"""
Shared Pinecone client wrapper used by embedding-service and retrieval-service.

Handles index creation/verification, upserts, queries, and deletes,
with tenant isolation via metadata filtering + namespaces.
"""
from __future__ import annotations
from typing import Any
from pinecone import Pinecone, ServerlessSpec

from common.config import get_settings
from common.logger import get_logger

settings = get_settings()
logger = get_logger("pinecone-client", settings.LOG_LEVEL)


class PineconeClient:
    _instance: "PineconeClient | None" = None

    def __init__(self):
        if not settings.PINECONE_API_KEY:
            logger.warning("PINECONE_API_KEY not set - Pinecone client running in stub mode")
            self.pc = None
            self.index = None
            return

        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self._ensure_index()
        self.index = self.pc.Index(settings.PINECONE_INDEX_NAME)

    def _ensure_index(self) -> None:
        existing = [idx["name"] for idx in self.pc.list_indexes()]
        if settings.PINECONE_INDEX_NAME not in existing:
            logger.info(f"Creating Pinecone index '{settings.PINECONE_INDEX_NAME}'")
            self.pc.create_index(
                name=settings.PINECONE_INDEX_NAME,
                dimension=settings.EMBEDDING_DIMENSIONS,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud=settings.PINECONE_CLOUD,
                    region=settings.PINECONE_ENVIRONMENT,
                ),
            )

    @classmethod
    def get_instance(cls) -> "PineconeClient":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def upsert(self, vectors: list[dict[str, Any]], namespace: str | None = None) -> int:
        """vectors: [{"id": str, "values": [float], "metadata": {...}}]"""
        if self.index is None:
            logger.warning("Stub mode: skipping upsert of %d vectors", len(vectors))
            return len(vectors)
        ns = namespace or settings.PINECONE_NAMESPACE
        result = self.index.upsert(vectors=vectors, namespace=ns)
        return result.get("upserted_count", len(vectors))

    def query(
        self,
        vector: list[float],
        top_k: int = 5,
        tenant_id: str | None = None,
        filters: dict[str, Any] | None = None,
        namespace: str | None = None,
    ) -> list[dict[str, Any]]:
        if self.index is None:
            logger.warning("Stub mode: returning empty query result")
            return []

        ns = namespace or settings.PINECONE_NAMESPACE
        metadata_filter = dict(filters or {})
        if tenant_id:
            metadata_filter["tenant_id"] = {"$eq": tenant_id}

        response = self.index.query(
            vector=vector,
            top_k=top_k,
            namespace=ns,
            filter=metadata_filter or None,
            include_metadata=True,
        )
        return [
            {
                "id": match["id"],
                "score": match["score"],
                "metadata": match.get("metadata", {}),
            }
            for match in response.get("matches", [])
        ]

    def delete(self, ids: list[str], namespace: str | None = None) -> None:
        if self.index is None:
            logger.warning("Stub mode: skipping delete of %d ids", len(ids))
            return
        ns = namespace or settings.PINECONE_NAMESPACE
        self.index.delete(ids=ids, namespace=ns)

    def delete_by_document(self, document_id: str, namespace: str | None = None) -> None:
        if self.index is None:
            return
        ns = namespace or settings.PINECONE_NAMESPACE
        self.index.delete(filter={"document_id": {"$eq": document_id}}, namespace=ns)
