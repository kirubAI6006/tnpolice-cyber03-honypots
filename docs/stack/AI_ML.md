# AI / ML

- LLM roles: draft reply, extract indicators, classify risk/MO, summarise, profile text. No scope control, no approvals.
- Orchestration: LangGraph typed state (case, engagement, conversation, observed indicators, contradictions, pending action).
- Structured outputs schema-validated; reject + retry once; else escalate to IO.
- Guard post-generation, deterministic.
- Extraction: LLM + regex/validators per type (phone, UPI, wallet checksum, URL).
- Semantic: pgvector embeddings (separate candidate signal); threshold configurable.
- Prompt-injection defence: content as data, narrow tools, no credentials in context.
- Eval harness: adaptive scenarios, extraction P/R, injection set, Tamil/English, latency.
- No training on case data. Model/prompt version logged per turn. See [AI_MODEL_CARD](../AI_MODEL_CARD.md).
