# Project Plan & SDLC Phases

Methodology: governance-first, sprint-gated, test-gated. Each sprint ends with code + tests + docs + demo + known limits. Detail: [../../IMPLEMENTATION.md](../../IMPLEMENTATION.md).

```mermaid
flowchart LR
  S0[S0 Readiness] --> S1[S1 Governance] --> S2[S2 Connectors] --> S3[S3 Conversation] --> S4[S4 Extraction]
  S4 --> S5[S5 Correlation] --> S6[S6 WhatsApp] --> S7[S7 E-commerce] --> S8[S8 Profiles/UI] --> S9[S9 Reports] --> S10[S10 Harden]
```

| Sprint | Scope | Exit criteria | Weeks | Status |
|---|---|---|---|---|
| S0 | Approvals, test accounts, synthetic data, OD owners | Signed baseline | pre | ⬜ |
| S1 | Case/engagement, approval, Guard, audit, RBAC | Prohibited + out-of-scope blocked | 1–2 | ⬜ |
| S2 | Connector protocol, mock, Telegram | Real Telegram msg recorded | 3–4 | ⬜ |
| S3 | LangGraph state, adaptive draft, pause/takeover | Multi-turn adaptive test | 5–6 | ⬜ |
| S4 | Extraction, normalisation, evidence hash | Indicators → source IDs | 7–8 | ⬜ |
| S5 | Correlation + review queue | Same UPI → pending → decision | 9–10 | ⬜ |
| S6 | WhatsApp Cloud API | Genuine test flow | 11–12 | ⬜ |
| S7 | Playwright agent, 2 mock sites | Both layouts, no hardcoded selectors | 13–14 | ⬜ |
| S8 | Profiles, MO, dashboard, graph | Claims evidence-linked | 15–16 | ⬜ |
| S9 | PDF, CSV/XLSX, manifest, verifier | Verify pass/fail | 17–18 | ⬜ |
| S10 | Security, red team, load, runbooks | Acceptance rows pass/blocked | 19–20 | ⬜ |

Legal/platform approvals may exceed 20 weeks; start early.
