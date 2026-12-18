# Feedback API

Мультитенантный сервис обратной связи: FastAPI, PostgreSQL, Redis и отдельный worker.

## Возможности
- Создание обращений с привязкой к `tenant_id`.
- Идемпотентность по паре `(tenant_id, Idempotency-Key)`.
- Валидация через Pydantic.
- Rate limit по tenant и IP через Redis.
- Асинхронная постановка уведомления в Redis-очередь и отдельный worker.
- PostgreSQL Row Level Security (RLS) как дополнительная изоляция.

> **Важно для production:** пример использует `X-Tenant-ID` как упрощённый способ передачи tenant. Не доверяйте этому заголовку от анонимного клиента. Получайте tenant из проверенной сессии/JWT/API key и связывайте его с пользователем на сервере. Также настройте TLS, секреты, мониторинг, резервные копии и реальный почтовый/тикетный адаптер.

## Быстрый запуск

```bash
cp .env.example .env
docker compose up --build
```

API: http://localhost:8000  
Swagger: http://localhost:8000/docs

Пример запроса:

```bash
curl -X POST http://localhost:8000/api/feedback \
  -H 'Content-Type: application/json' \
  -H 'X-Tenant-ID: 11111111-1111-4111-8111-111111111111' \
  -H 'Idempotency-Key: demo-request-001' \
  -d '{
    "email": "user@example.com",
    "subject": "Не открывается отчёт",
    "message": "При открытии отчёта появляется ошибка.",
    "category": "technical"
  }'
```

Повторите запрос с тем же `Idempotency-Key`: API вернёт ранее созданное обращение, не создавая дубль.

## Локальный запуск без Docker

Нужны Python 3.11+, PostgreSQL и Redis.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Создайте базу и примените `migrations/001_feedback.sql`, затем запустите в двух терминалах:

```bash
uvicorn app.main:app --reload
python -m app.worker
```

## Переменные окружения

Смотрите `.env.example`. `DATABASE_URL` должен иметь формат `postgresql+asyncpg://...`.

## API

- `GET /health` — проверка доступности процесса.
- `POST /api/feedback` — создать обращение.

Статусы по умолчанию: `new`, далее их можно менять отдельным защищённым административным API.

## RLS

Миграция включает RLS и политику на `app.current_tenant`. Приложение выставляет tenant-контекст в рамках транзакции перед запросом. В production используйте отдельную роль БД без `BYPASSRLS` и не выдавайте приложению владельца таблиц. Владельцы таблиц обычно обходят RLS, если не включён `FORCE ROW LEVEL SECURITY`.

## Тесты

```bash
pytest
```
