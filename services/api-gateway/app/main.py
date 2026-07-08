from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers
from app.routes import router

settings = get_settings()
logger = get_logger("api-gateway", settings.LOG_LEVEL)

app = FastAPI(title="Enterprise RAG - API Gateway", version="1.0.0")
register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "api-gateway"}
