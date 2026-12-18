import json
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import FeedbackMessage
from app.schemas import FeedbackCreate
from app.redis_client import redis_client


async def create_feedback(
    session: AsyncSession,
    *,
    tenant_id: UUID,
    idempotency_key: str,
    payload: FeedbackCreate,
    ip_hash: str,
    user_agent: str | None,
) -> tuple[FeedbackMessage, bool]:
    existing = await session.scalar(
        select(FeedbackMessage).where(
            FeedbackMessage.tenant_id == tenant_id,
            FeedbackMessage.idempotency_key == idempotency_key,
        )
    )
    if existing:
        return existing, False

    item = FeedbackMessage(
        tenant_id=tenant_id,
        email=str(payload.email),
        subject=payload.subject,
        message=payload.message,
        category=payload.category.value,
        status="new",
        idempotency_key=idempotency_key,
        ip_hash=ip_hash,
        user_agent=user_agent[:512] if user_agent else None,
    )
    session.add(item)
    try:
        await session.commit()
    except IntegrityError:
        # Одновременные повторы могут столкнуться на UNIQUE constraint.
        await session.rollback()
        existing = await session.scalar(
            select(FeedbackMessage).where(
                FeedbackMessage.tenant_id == tenant_id,
                FeedbackMessage.idempotency_key == idempotency_key,
            )
        )
        if existing:
            return existing, False
        raise

    await session.refresh(item)
    # Отправка уведомления вынесена из HTTP-запроса.
    await redis_client.lpush(
        "feedback:notifications",
        json.dumps({"feedback_id": str(item.id), "tenant_id": str(tenant_id)}),
    )
    return item, True
