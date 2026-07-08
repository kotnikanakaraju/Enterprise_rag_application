from common.models import DocumentChunk, RetrievalResult, RAGQueryRequest


def test_document_chunk_defaults():
    chunk = DocumentChunk(
        chunk_id="c1", document_id="d1", tenant_id="t1", text="hello world"
    )
    assert chunk.chunk_index == 0
    assert chunk.metadata == {}


def test_retrieval_result_score_type():
    result = RetrievalResult(chunk_id="c1", document_id="d1", text="hi", score=0.87)
    assert isinstance(result.score, float)


def test_rag_query_request_top_k_default():
    req = RAGQueryRequest(tenant_id="t1", query="What is RAG?")
    assert req.top_k == 5
