"""
Orchestrates the RAG flow: retrieve relevant chunks, build a grounded prompt,
and generate an answer using the configured LLM provider (Anthropic or OpenAI).
"""
import httpx

from common.config import get_settings
from common.logger import get_logger
from common.models import RetrievalResult

settings = get_settings()
logger = get_logger("llm-service", settings.LOG_LEVEL)

SYSTEM_PROMPT = """You are an enterprise knowledge assistant. Answer the user's question \
using ONLY the provided context. If the context does not contain the answer, say you \
don't have enough information rather than guessing. Cite sources using [doc_id] notation."""


async def _fetch_context(tenant_id: str, query: str, top_k: int, filters: dict) -> list[RetrievalResult]:
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            f"{settings.RETRIEVAL_SERVICE_URL}/api/v1/retrieve",
            json={"tenant_id": tenant_id, "query": query, "top_k": top_k, "filters": filters},
        )
        resp.raise_for_status()
        data = resp.json()
        return [RetrievalResult(**r) for r in data["results"]]


def _build_context_block(results: list[RetrievalResult]) -> str:
    blocks = []
    for r in results:
        blocks.append(f"[{r.document_id}] (score={r.score:.3f})\n{r.text}")
    return "\n\n---\n\n".join(blocks) if blocks else "No relevant context found."


async def _call_anthropic(user_prompt: str) -> str:
    import anthropic

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=settings.LLM_MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return "".join(block.text for block in message.content if block.type == "text")


async def _call_openai(user_prompt: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )
    return completion.choices[0].message.content


async def generate_rag_answer(
    tenant_id: str, query: str, top_k: int = 5, filters: dict | None = None
) -> tuple[str, list[RetrievalResult]]:
    results = await _fetch_context(tenant_id, query, top_k, filters or {})
    context = _build_context_block(results)

    user_prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"

    if settings.LLM_PROVIDER == "anthropic" and settings.ANTHROPIC_API_KEY:
        answer = await _call_anthropic(user_prompt)
    elif settings.OPENAI_API_KEY:
        answer = await _call_openai(user_prompt)
    else:
        logger.warning("No LLM API key configured - returning context-only stub answer")
        answer = f"[STUB - no LLM key configured] Retrieved {len(results)} relevant chunks."

    return answer, results
