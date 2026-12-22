# Backend

- FastAPI `/api/v1`; routers → services → repositories; `require_roles` + case-scope dependency on every router.
- Webhooks: signature verify, idempotency key, dedup table, ack fast then enqueue.
- Connector packages isolated; import-lint bans platform SDKs elsewhere.
- Guard module: pure functions, no LLM, called by dispatch service only path to `connector.send`.
- Dispatch service: atomic state check (paused/taken-over/stopped) + kill switch under row lock.
- Workers: Redis queue, retry-safe, checkpointed LangGraph state in Postgres.
- Evidence service: SHA-256 at ingest; manifest + verify.
- Audit: write-through; hash = SHA-256(prev_hash ‖ canonical JSON); DB trigger blocks UPDATE/DELETE.
- DB roles: app (no ALTER on audit), read-only analytics.
- Structured logs, no message content or secrets; trace id per turn.
