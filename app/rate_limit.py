import hashlib
from fastapi import HTTPException, status
from app.config import settings
from app.redis_client import redis_client


async def enforce_rate_limit(tenant_id: str, client_ip: str) -> str:
    # Хэшируем IP, чтобы не хранить исходный адрес в ключах Redis/БД.
    ip_hash = hashlib.sha256(client_ip.encode("utf-8")).hexdigest()
    keys = [
        f"feedback:rate:tenant:{tenant_id}",
        f"feedback:rate:ip:{ip_hash}",
    ]

    for key in keys:
        count = await redis_client.incr(key)
        if count == 1:
            await redis_client.expire(key, settings.rate_limit_window_seconds)
        if count > settings.rate_limit_count:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Слишком много обращений. Попробуйте позже.",
            )
    return ip_hash
