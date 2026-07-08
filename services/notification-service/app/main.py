from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any

from common.config import get_settings
from common.logger import get_logger
from common.exceptions import register_exception_handlers
from app.notifier import send_webhook, log_notification

settings = get_settings()
logger = get_logger("notification-service", settings.LOG_LEVEL)

app = FastAPI(title="Notification Service", version="1.0.0")
register_exception_handlers(app)


class NotifyRequest(BaseModel):
    event_type: str
    payload: dict[str, Any] = {}
    webhook_url: str | None = None


@app.get("/health")
def health():
    return {"status": "ok", "service": "notification-service"}


@app.post("/api/v1/notify")
async def notify(request: NotifyRequest):
    log_notification(request.event_type, request.payload)
    if request.webhook_url:
        success = await send_webhook(request.webhook_url, request.payload)
        return {"delivered": success}
    return {"delivered": True, "channel": "log"}
