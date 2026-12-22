-- PostgreSQL 16 + pgvector pilot migration for P3 Interactive Honeypots
CREATE EXTENSION IF NOT EXISTS vector;

-- Least-privilege roles (run as DBA during pilot install)
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'p3_app') THEN
    CREATE ROLE p3_app LOGIN;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'p3_readonly') THEN
    CREATE ROLE p3_readonly LOGIN;
  END IF;
END $$;

-- Semantic embedding sidecar table (pgvector)
CREATE TABLE IF NOT EXISTS indicator_embedding (
  indicator_id VARCHAR(64) PRIMARY KEY,
  embedding vector(384) NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

-- Append-only audit immutability trigger
CREATE OR REPLACE FUNCTION p3_block_audit_mutation() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'audit_event is append-only; UPDATE and DELETE are forbidden';
END;
$$ LANGUAGE plpgsql;

-- Immutable raw message body trigger
CREATE OR REPLACE FUNCTION p3_block_message_mutation() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'raw message body/sha256 is immutable';
END;
$$ LANGUAGE plpgsql;
