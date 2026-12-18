from uuid import UUID
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.rate_limit import enforce_rate_limit
from app.schemas import FeedbackCreate, FeedbackOut
from app.service import create_feedback

app = FastAPI(title="Feedback API", version="1.0.0")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/feedback", response_model=FeedbackOut, status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    payload: FeedbackCreate,
    request: Request,
    tenant_header: str = Header(alias="X-Tenant-ID"),
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=8, max_length=128),
    session: AsyncSession = Depends(get_session),
):
    try:
        tenant_id = UUID(tenant_header)
    except ValueError:
        raise HTTPException(status_code=400, detail="Некорректный X-Tenant-ID")

    # Устанавливаем tenant-контекст в транзакции для PostgreSQL RLS.
    await session.execute(
        text("SELECT set_config('app.current_tenant', :tenant_id, true)"),
        {"tenant_id": str(tenant_id)},
    )

    client_ip = request.client.host if request.client else "unknown"
    ip_hash = await enforce_rate_limit(str(tenant_id), client_ip)
    item, created = await create_feedback(
        session,
        tenant_id=tenant_id,
        idempotency_key=idempotency_key,
        payload=payload,
        ip_hash=ip_hash,
        user_agent=request.headers.get("user-agent"),
    )
    # При повторе идемпотентного запроса возвращаем существующую запись.
    return item
