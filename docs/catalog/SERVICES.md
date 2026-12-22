# Services (planned)

| Service | Responsibility |
|---|---|
| api | FastAPI: auth, RBAC, case, engagement, reports |
| governance | Approval, scope policy, Guard, limits, kill switch |
| dispatch | Only path to `connector.send`; atomic state + Guard check |
| connector-telegram / -whatsapp / -meta / -x | Platform adapters, webhooks, health |
| orchestrator | LangGraph agents + checkpoints |
| ecommerce-worker | Playwright, isolated egress, hard stops |
| extraction | Normalise + validate indicators |
| correlation | Exact/fuzzy/semantic candidates, graph |
| profiling | Profiles, claims, MO |
| evidence | Hashing, store, manifest, verify |
| report | PDF, CSV/XLSX |
| audit | Hash-chained append-only log |
| realtime | WebSocket fan-out via Redis |
| postgres / redis / object-store / ollama | Infrastructure |
