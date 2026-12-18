CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS feedback_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL,
    user_id UUID NULL,
    email VARCHAR(255) NOT NULL,
    subject VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    category VARCHAR(50) NOT NULL DEFAULT 'general',
    status VARCHAR(20) NOT NULL DEFAULT 'new',
    idempotency_key VARCHAR(128) NOT NULL,
    ip_hash VARCHAR(64),
    user_agent VARCHAR(512),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_feedback_idempotency UNIQUE (tenant_id, idempotency_key),
    CONSTRAINT ck_feedback_status CHECK (status IN ('new', 'in_progress', 'resolved', 'closed'))
);

CREATE INDEX IF NOT EXISTS idx_feedback_tenant_status
    ON feedback_messages (tenant_id, status);
CREATE INDEX IF NOT EXISTS idx_feedback_created
    ON feedback_messages (created_at DESC);

ALTER TABLE feedback_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE feedback_messages FORCE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS feedback_tenant_isolation ON feedback_messages;
CREATE POLICY feedback_tenant_isolation ON feedback_messages
    USING (tenant_id = NULLIF(current_setting('app.current_tenant', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant', true), '')::uuid);
