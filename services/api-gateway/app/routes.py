"""
Reverse-proxy style routes forwarding to downstream microservices.
Keeps the client-facing surface stable while internal services evolve independently.
"""
import httpx
from fastapi import APIRouter, Request, Header, HTTPException

from common.config import get_settings

settings = get_settings()
router = APIRouter()


async def _forward(method: str, url: str, **kwargs) -> httpx.Response:
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.request(method, url, **kwargs)
    return resp


async def _verify_token(authorization: str | None):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    resp = await _forward(
        "GET",
        f"{settings.AUTH_SERVICE_URL}/api/v1/auth/verify",
        headers={"Authorization": authorization},
    )
    if resp.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return resp.json()["claims"]


@router.post("/api/v1/auth/login")
async def login(request: Request):
    body = await request.json()
    resp = await _forward("POST", f"{settings.AUTH_SERVICE_URL}/api/v1/auth/login", json=body)
    return resp.json()


@router.post("/api/v1/documents/ingest")
async def ingest_document(request: Request, authorization: str | None = Header(default=None)):
    await _verify_token(authorization)
    form = await request.form()
    files = {"file": (form["file"].filename, await form["file"].read())}
    data = {k: v for k, v in form.items() if k != "file"}
    resp = await _forward(
        "POST", f"{settings.INGESTION_SERVICE_URL}/api/v1/ingest", data=data, files=files
    )
    return resp.json()


@router.post("/api/v1/query")
async def rag_query(request: Request, authorization: str | None = Header(default=None)):
    claims = await _verify_token(authorization)
    body = await request.json()
    body.setdefault("tenant_id", claims.get("tenant_id"))
    resp = await _forward("POST", f"{settings.LLM_SERVICE_URL}/api/v1/rag/query", json=body)
    return resp.json()


@router.post("/api/v1/retrieve")
async def retrieve(request: Request, authorization: str | None = Header(default=None)):
    claims = await _verify_token(authorization)
    body = await request.json()
    body.setdefault("tenant_id", claims.get("tenant_id"))
    resp = await _forward("POST", f"{settings.RETRIEVAL_SERVICE_URL}/api/v1/retrieve", json=body)
    return resp.json()


@router.get("/api/v1/documents/{document_id}/status")
async def document_status(document_id: str, authorization: str | None = Header(default=None)):
    await _verify_token(authorization)
    resp = await _forward(
        "GET", f"{settings.INGESTION_SERVICE_URL}/api/v1/documents/{document_id}/status"
    )
    return resp.json()
