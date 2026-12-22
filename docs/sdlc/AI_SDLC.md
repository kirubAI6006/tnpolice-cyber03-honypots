# AI SDLC

- Governance before autonomy: Guard + audit exist before any LLM-driven send.
- Prompts, model versions, state schemas versioned in repo; recorded per turn in `ai_action`.
- Structured outputs validated by schema; Guard post-generation.
- Eval gates per sprint: adaptive conversation, extraction P/R, injection suite, scope-escape red team, latency.
- Synthetic data only for dev/demo; no real suspect engagement.
- Human review of every first message; investigator decides all correlations.
- Contract tests per connector; mock labelled mock.
- Each step reports: files changed, tests run (actual output), risks.
- Model change = re-run eval + Guard suite before use.
