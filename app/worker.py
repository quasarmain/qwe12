import asyncio
import json
import logging

from app.redis_client import redis_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("feedback-worker")


async def process_notification(payload: dict) -> None:
    # Замените этот адаптер на отправку email, Slack или создание тикета.
    # Не логируйте текст обращения и email пользователя.
    logger.info(
        "Получено обращение для доставки: feedback_id=%s tenant_id=%s",
        payload.get("feedback_id"),
        payload.get("tenant_id"),
    )


async def main() -> None:
    logger.info("Feedback worker запущен")
    while True:
        result = await redis_client.brpop("feedback:notifications", timeout=5)
        if result is None:
            continue
        _, raw_payload = result
        try:
            await process_notification(json.loads(raw_payload))
        except Exception:
            logger.exception("Ошибка обработки уведомления")


if __name__ == "__main__":
    asyncio.run(main())
