# Architecture

```text
Dashboard (React) ──HTTPS/WS──> FastAPI (authN, RBAC, case/engagement/report APIs)
                                   │
                    Governance & Policy layer (approval, scope, Guard, limits, kill switch)
                                   │
                    LangGraph core (Conversation · Extraction · Correlation · Profiling · Risk · human interrupts)
                     │                 │                      │
              Connectors          E-commerce agent       Intelligence services
       (Telegram, WhatsApp,      (Playwright, a11y       (normalise, exact/fuzzy/
        Messenger, IG, X)         tree, safe actions)      semantic, profile, MO)
                     └──────────────┬──────────────┘
          Message bus + evidence: PostgreSQL · pgvector · Redis · encrypted object store
```

## Rules
1. Agents never import platform SDKs; only connector packages.
2. Every outbound action passes Guard immediately before dispatch.
3. Guard deterministic, independently testable, no LLM inside.
4. AI cannot modify its own approval scope.
5. Raw messages separate from AI summaries/annotations.
6. Every extraction cites source message/record.
7. Correlation → candidate links; never identity merge.
8. Every human + AI action audited.
9. Connector reports real capabilities and status.
10. Browser limited to approved domains + permitted interfaces.
11. P3 internet-facing zone never merged with P2 air-gapped environment.

## Connector contract
`connect(auth_ref)`, `receive()`, `send(conv_id, text, metadata)`, `fetch_history(conv_id, since)`, `status()`, `capabilities()`, `errors()`.
Status: `CONNECTED` (creds + webhook + capability verified) · `RESTRICTED` · `PENDING_APPROVAL` · `ERROR` · `DISABLED`.

## Conversation workflow
Inbound (verified, deduped) → persist raw + hash → load state → extract → risk classify → draft reply (≤1 question) → Guard → [allow: dispatch + audit | deny: pause + alert] → update state. Pause/takeover = atomic dispatch lock checked at dispatch.

## Agents
| Agent | Role |
|---|---|
| ConversationManager | Context, adapt to new facts, contradictions, draft reply or wait/clarify/escalate |
| InformationExtraction | Phone, email, UPI, bank, wallet, URL, alias, location → OBSERVED/CLAIMED/INFERRED |
| IntelligenceCorrelation | Exact/fuzzy/semantic candidates, case-scoped |
| ProfilingReporting | Profile + claims + MO, reports |
| Guard/Policy | Deterministic checks (not an LLM) |

## Data flow separation
Raw message · platform metadata · AI summary · AI indicator · investigator annotation · correlation decision · export package — separate records, separate permissions.

## Graph
NetworkX initially. Edges: `DISCLOSED_IN`, `SAME_IDENTIFIER`, `POSSIBLE_SIMILARITY`, `REFERENCED_BY`, `REVIEWED_AND_ACCEPTED`. No `SAME_PERSON`.

Services: [catalog/SERVICES.md](catalog/SERVICES.md) · Zones: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).
