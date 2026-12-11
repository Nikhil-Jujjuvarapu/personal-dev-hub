-- LLM request logging for the AI Research Workspace.
-- Run this once against the postgres database.

CREATE SCHEMA IF NOT EXISTS prja;
SET search_path TO prja, public;

CREATE TABLE IF NOT EXISTS llm_requests (
    id BIGSERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES research_sessions(id) ON DELETE SET NULL,
    node VARCHAR(80) NOT NULL,
    provider VARCHAR(50) NOT NULL,
    model VARCHAR(150) NOT NULL,
    prompt TEXT NOT NULL,
    response TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'started'
        CHECK (status IN ('started', 'completed', 'failed')),
    error TEXT,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    duration_ms INTEGER
);

CREATE INDEX IF NOT EXISTS idx_llm_requests_session_id
    ON llm_requests(session_id);

CREATE INDEX IF NOT EXISTS idx_llm_requests_started_at
    ON llm_requests(started_at);
