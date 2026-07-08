"""
Aggregates health checks across all services and exposes Prometheus-compatible metrics.
"""
import httpx
from fastapi import FastAPI
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers

settings = get_settings()
logger = get_logger("monitoring-service", settings.LOG_LEVEL)

app = FastAPI(title="Monitoring Service", version="1.0.0")
register_exception_handlers(app)

REQUEST_COUNT = Counter("rag_platform_requests_total", "Total requests seen", ["service"])
REQUEST_LATENCY = Histogram("rag_platform_request_latency_seconds", "Request latency", ["service"])

SERVICES = {
    "api-gateway": settings.AUTH_SERVICE_URL.replace("auth-service", "api-gateway").replace(":8001", ":8000"),
    "auth-service": settings.AUTH_SERVICE_URL,
    "ingestion-service": settings.INGESTION_SERVICE_URL,
    "chunking-service": settings.CHUNKING_SERVICE_URL,
    "embedding-service": settings.EMBEDDING_SERVICE_URL,
    "retrieval-service": settings.RETRIEVAL_SERVICE_URL,
    "llm-service": settings.LLM_SERVICE_URL,
    "notification-service": settings.NOTIFICATION_SERVICE_URL,
}


@app.get("/health")
def health():
    return {"status": "ok", "service": "monitoring-service"}


@app.get("/api/v1/system/health")
async def system_health():
    results = {}
    async with httpx.AsyncClient(timeout=5.0) as client:
        for name, url in SERVICES.items():
            try:
                resp = await client.get(f"{url}/health")
                results[name] = "healthy" if resp.status_code == 200 else "unhealthy"
            except Exception:
                results[name] = "unreachable"
    return results


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
