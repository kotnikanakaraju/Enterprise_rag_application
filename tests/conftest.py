import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
os.environ.setdefault("PINECONE_API_KEY", "")
os.environ.setdefault("OPENAI_API_KEY", "")
os.environ.setdefault("ANTHROPIC_API_KEY", "")


@pytest.fixture
def sample_text():
    return (
        "Enterprise RAG platforms combine retrieval and generation. "
        "They chunk documents, embed them into vectors, store them in a vector "
        "database like Pinecone, and retrieve the most relevant chunks at query time. "
        "The retrieved context is then passed to a large language model to produce "
        "a grounded, cited answer for the end user."
    ) * 5
