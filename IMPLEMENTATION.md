# Master Implementation Plan (sprint-gated)

Rule: **markdown only until review.** After approval, implement one sprint at a time. No sprint closes until exit gate + tests pass and demo is signed. Honest status only (tracker: [docs/sdlc/IMPLEMENTATION_PLAN.md](docs/sdlc/IMPLEMENTATION_PLAN.md)). Legal, platform, account approvals start **before** engineering.

```mermaid
flowchart LR
  S0[S0 Readiness] --> S1[S1 Governance+Guard] --> S2[S2 Connectors+Telegram] --> S3[S3 Conversation state]
  S3 --> S4[S4 Extraction+Evidence] --> S5[S5 Correlation] --> S6[S6 WhatsApp] --> S7[S7 E-commerce agent]
  S7 --> S8[S8 Profiles+Dashboard] --> S9[S9 Reports+Evidence bundle] --> S10[S10 Harden+Demo]
```

## Hard rules (every sprint)
1. Guard is deterministic code, runs immediately before every dispatch. Prompt rules never sufficient.
2. AI agents never import platform SDKs; only connector packages do.
3. AI cannot modify its own engagement scope.
4. Raw messages immutable; AI summaries/annotations stored separately.
5. Every extraction cites source message; labelled OBSERVED/CLAIMED/INFERRED.
6. Correlation = candidate only. No auto identity merge. No `SAME_PERSON` edge from shared indicator.
7. Connector status from real health check. Mock never labelled live. No assumed-success matrix.
8. Counterparty text and web content = untrusted data, never instructions.
9. Secrets in keyring/vault only; never in DB, logs, fixtures, frontend.
10. Per step report: files changed, tests run (actual output), risks.
11. Demo only with test accounts, consenting participants, authorised sites, synthetic data.
12. P3 zone never co-hosted with P2 air-gapped environment.

## Sprints (20-week baseline)

| Sprint | Weeks | Deliverables | Exit gate (demo) |
|---|---|---|---|
| **S0 Readiness** | pre | Scope approval; Legal Cell + sanction process (OD-01/02/03); test accounts + platform permissions (OD-04/05); LLM/hosting decision (OD-06); synthetic data set; labelled correlation set | Signed baseline + OD blockers owned |
| **S1 Governance & Guard** | 1–2 | Case/engagement model; approval workflow; scope policy; hard-block rules; hash-chained audit; RBAC | Out-of-scope + prohibited actions blocked; expired/revoked blocked |
| **S2 Connector foundation** | 3–4 | `PlatformConnector` protocol; status model; mock connector; Telegram Bot API connector; webhook signature + idempotency | Real Telegram test message received + recorded |
| **S3 Conversation state** | 5–6 | LangGraph typed state; durable checkpoints; adaptive draft; escalation; pause/takeover lock | Multi-turn adaptive test conversation; takeover stops AI |
| **S4 Extraction & Evidence** | 7–8 | Indicator extraction; normalisation; raw evidence store; SHA-256; contradiction record | Indicators link to source message IDs |
| **S5 Correlation** | 9–10 | Exact/fuzzy/semantic services; review queue; accept/reject history | Same test UPI in 2 conversations → pending EXACT → human decision |
| **S6 WhatsApp** | 11–12 | WhatsApp Cloud API test number; webhook verify; send/receive | Genuine permitted receive/reply flow |
| **S7 E-commerce agent** | 13–14 | Playwright sandbox; accessibility-tree locator; hard stops (CAPTCHA/login/checkout); egress allowlist; 2 mock sites | Both layouts work, no site-specific selectors; unsupported → clear stop |
| **S8 Profiles & Dashboard** | 15–16 | Profile service + claims; MO analysis; command centre; conversation workspace; graph | Profile claims all evidence-linked |
| **S9 Reports & Evidence bundle** | 17–18 | PDF report; CSV/XLSX; manifest; verify utility | Verifier passes valid, fails modified |
| **S10 Harden & Demo** | 19–20 | Security tests (RBAC, SSRF, injection, webhook); red team; load; backup/restore; runbooks; honest matrix | All mandatory acceptance rows pass or formally blocked |

Messenger / Instagram / X: connector interface + capability assessment only; status honest (`RESTRICTED`/`PENDING_APPROVAL`) until live-tested.

## First 14 days (after S0 approval)
- D1–3 governance + foundation: repo, Postgres, case/engagement schema, audit chain, Guard rules list.
- D4–6 connector contract, mock connector, Telegram test bot.
- D7–9 conversation state (LangGraph), pause/takeover lock.
- D10–11 extraction + evidence hash.
- D12–14 exact correlation + minimal UI (inbox, approval, indicator panel).

## Review checkpoints (you approve before next sprint)
After S1, S4, S7, S10. Intermediate sprints demoed; may roll on if gates pass.

## Starter prompts
Engineering prompts C1–C6 (Guard, connector + Telegram, conversation manager, e-commerce agent, correlation + profile, evidence + report) in source BRD §24: [Project_3_Interactive_Honeypots_BRD_and_Implementation_Plan.md](Project_3_Interactive_Honeypots_BRD_and_Implementation_Plan.md). Master prompt §23.

## Before coding: decisions needed
See [docs/DECISIONS_AND_ASSUMPTIONS.md](docs/DECISIONS_AND_ASSUMPTIONS.md) §Open — chiefly OD-01 legal approval, OD-02 sanction authority, OD-04/05 platform permissions, OD-06 LLM + hosting.
