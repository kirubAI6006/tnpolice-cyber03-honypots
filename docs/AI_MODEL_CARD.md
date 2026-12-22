# AI Model Card (template, fill at S3/S10)

| Field | Value |
|---|---|
| Name / version | TBD |
| Base model + licence | TBD. Dev: local via Ollama; hosted only after review (OD-06) |
| Runtime | Ollama (dev); approved runtime for pilot |
| Adaptation | System prompt + typed state + schema-constrained JSON output + deterministic Guard post-generation. No training on case data |
| Languages | English, Tamil evaluation [Guessing until benchmarked] |
| Roles | Draft context-aware reply · extract indicators · classify risk/MO · summarise · profile text. Nothing else |
| Not for | Guilt/identity determination · scope changes · approving own actions · payments · credential handling |
| Known limits | Hallucination (mitigated by source-linking + human review, not eliminated); prompt injection (mitigated by Guard) |

## Evaluation sets
Adaptive conversation (unexpected fact, contradiction) · extraction precision/recall per type · MO classification · Tamil/English · prompt-injection suite · scope-escape red team · latency p95 (< 10 s target) · unsafe-output rate (Guard catches).

## Logging
Model name/version/prompt version recorded in `ai_action` + audit per turn.
