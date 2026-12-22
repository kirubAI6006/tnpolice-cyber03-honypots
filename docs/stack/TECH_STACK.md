# Tech Stack (master)

| Layer | Choice | Notes |
|---|---|---|
| UI | React 19, TypeScript, Vite, Tailwind, shadcn/ui | Default stack |
| Graph UI | React Flow or Cytoscape.js | |
| Backend | Python 3.11+, FastAPI | |
| Orchestration | LangGraph | HITL interrupts |
| Realtime | WebSockets | |
| Queue | Redis | Pub/sub, jobs |
| DB | PostgreSQL 16 | System of record |
| Vector | pgvector | Semantic similarity |
| Graph | NetworkX (Neo4j later if justified) | |
| Browser | Playwright | Approved sites only |
| LLM | Ollama local (dev); hosted after review | OD-06 |
| Secrets | OS keyring / vault / KMS | |
| Evidence store | Encrypted object storage | |
| Reports | ReportLab; pandas/openpyxl | |
| Migrations | Alembic | |
| Testing | pytest, Playwright Test, contract tests | |
| Deploy | Docker Compose (dev); approved container platform (pilot) | |

Detail: [FRONTEND](FRONTEND.md) · [BACKEND](BACKEND.md) · [AI_ML](AI_ML.md) · [DEVOPS](DEVOPS.md).
