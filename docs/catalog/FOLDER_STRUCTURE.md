# Folder Structure (planned)

```text
tnpolice-03-cyber-honeypots/
├── README.md  IMPLEMENTATION.md  honeypots-brd.md
├── docs/                      # this documentation
├── backend/
│   ├── app/
│   │   ├── api/               # routers, webhooks
│   │   ├── services/          # case, engagement, dispatch, evidence, report
│   │   ├── governance/        # guard.py, policy, approvals (no LLM)
│   │   ├── agents/            # langgraph: conversation, extraction, correlation, profiling
│   │   ├── connectors/        # base.py, telegram/, whatsapp/, meta/, x/, mock/
│   │   ├── ecommerce/         # playwright agent, hard stops, allowlist
│   │   ├── intelligence/      # normalise, match, graph, profile
│   │   ├── models/ repositories/ schemas/
│   │   └── audit/
│   ├── migrations/            # Alembic
│   └── tests/                 # unit, contract, guard, security, evidence
├── frontend/src/{pages,components,hooks,store,lib}
├── mocksites/                 # two authorised mock e-commerce sites
├── data/synthetic/
├── tools/verify_evidence/     # manifest verifier CLI
├── deploy/                    # compose, zone policies
└── .github/ or ci/
```
Lint rule: platform SDK imports allowed only under `connectors/`.
