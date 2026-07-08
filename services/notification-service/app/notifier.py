"""Sends notifications (email/webhook/Slack) about ingestion or system events."""
import httpx
from common.logger import get_logger
from common.config import get_settings

settings = get_settings()
logger = get_logger("notification-service", settings.LOG_LEVEL)


async def send_webhook(url: str, payload: dict) -> bool:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Webhook notification failed: {e}")
        return False


def log_notification(event_type: str, payload: dict) -> None:
    logger.info(f"Notification [{event_type}]: {payload}")
