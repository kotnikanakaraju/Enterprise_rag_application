"""Shared Pydantic models exchanged between services."""
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime, timezone


class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    tenant_id: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    chunk_index: int = 0


class EmbeddingRecord(BaseModel):
    chunk_id: str
    document_id: str
    tenant_id: str
    vector: list[float]
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class IngestionRequest(BaseModel):
    tenant_id: str
    document_id: Optional[str] = None
    filename: str
    source_uri: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class IngestionResponse(BaseModel):
    document_id: str
    status: str
    chunks_created: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RetrievalQuery(BaseModel):
    tenant_id: str
    query: str
    top_k: int = 5
    filters: dict[str, Any] = Field(default_factory=dict)


class RetrievalResult(BaseModel):
    chunk_id: str
    document_id: str
    text: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class RetrievalResponse(BaseModel):
    query: str
    results: list[RetrievalResult]


class RAGQueryRequest(BaseModel):
    tenant_id: str
    query: str
    top_k: int = 5
    conversation_id: Optional[str] = None
    filters: dict[str, Any] = Field(default_factory=dict)


class RAGQueryResponse(BaseModel):
    answer: str
    sources: list[RetrievalResult]
    conversation_id: Optional[str] = None
