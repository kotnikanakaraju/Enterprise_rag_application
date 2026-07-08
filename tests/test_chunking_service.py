"""Tests for services/chunking-service (chunking-service package name has a dash,
so we import it directly by adjusting sys.path)."""
import sys
import os

for mod in list(sys.modules):
    if mod == "app" or mod.startswith("app."):
        del sys.modules[mod]

service_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../services/chunking-service"))
sys.path.insert(0, service_path)
from app.chunker import chunk_document  # noqa: E402


def test_chunk_document_basic(sample_text):
    chunks = chunk_document(
        document_id="doc-1",
        tenant_id="tenant-1",
        text=sample_text,
        metadata={"filename": "test.txt"},
        chunk_size=200,
        chunk_overlap=40,
    )
    assert len(chunks) > 1
    for c in chunks:
        assert c.document_id == "doc-1"
        assert c.tenant_id == "tenant-1"
        assert len(c.text) <= 200 + 40 + 5  # allow small slack from overlap merges


def test_chunk_document_empty_text():
    chunks = chunk_document("doc-2", "tenant-1", "", {})
    assert chunks == []


def test_chunk_document_short_text_single_chunk():
    chunks = chunk_document("doc-3", "tenant-1", "short text", {}, chunk_size=800)
    assert len(chunks) == 1
    assert chunks[0].text == "short text"
