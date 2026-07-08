"""Verifies PineconeClient runs safely in stub mode when no API key is configured
(useful for CI where secrets aren't available)."""
from common.pinecone_client import PineconeClient


def test_stub_mode_upsert_and_query():
    client = PineconeClient()  # no PINECONE_API_KEY set in test env
    assert client.index is None

    upserted = client.upsert([{"id": "v1", "values": [0.1, 0.2], "metadata": {}}])
    assert upserted == 1

    results = client.query(vector=[0.1, 0.2], top_k=3, tenant_id="tenant-1")
    assert results == []
