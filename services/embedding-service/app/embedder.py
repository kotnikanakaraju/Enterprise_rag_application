"""
Generates vector embeddings and upserts them into Pinecone.
Supports OpenAI embeddings or local sentence-transformers as a fallback.
"""
from common.config import get_settings
from common.logger import get_logger
from common.pinecone_client import PineconeClient

settings = get_settings()
logger = get_logger("embedding-service", settings.LOG_LEVEL)

_st_model = None  # lazy-loaded sentence-transformers model


def _embed_openai(texts: list[str]) -> list[list[float]]:
    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.embeddings.create(model=settings.EMBEDDING_MODEL, input=texts)
    return [d.embedding for d in response.data]


def _embed_local(texts: list[str]) -> list[list[float]]:
    global _st_model
    if _st_model is None:
        from sentence_transformers import SentenceTransformer

        _st_model = SentenceTransformer("all-MiniLM-L6-v2")
    return [vec.tolist() for vec in _st_model.encode(texts)]


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if settings.EMBEDDING_PROVIDER == "openai" and settings.OPENAI_API_KEY:
        return _embed_openai(texts)
    logger.info("Falling back to local sentence-transformers embeddings")
    return _embed_local(texts)


def embed_and_upsert_chunks(chunks: list[dict]) -> int:
    """chunks: list of DocumentChunk-shaped dicts."""
    if not chunks:
        return 0

    texts = [c["text"] for c in chunks]
    vectors = generate_embeddings(texts)

    pinecone_client = PineconeClient.get_instance()
    upsert_payload = []
    for chunk, vector in zip(chunks, vectors):
        upsert_payload.append(
            {
                "id": chunk["chunk_id"],
                "values": vector,
                "metadata": {
                    "document_id": chunk["document_id"],
                    "tenant_id": chunk["tenant_id"],
                    "chunk_index": chunk.get("chunk_index", 0),
                    "text": chunk["text"][:4000],  # Pinecone metadata size limits
                    **{k: v for k, v in chunk.get("metadata", {}).items() if isinstance(v, (str, int, float, bool))},
                },
            }
        )

    upserted = pinecone_client.upsert(upsert_payload, namespace=chunks[0]["tenant_id"])
    logger.info(f"Upserted {upserted} vectors into Pinecone")
    return upserted
