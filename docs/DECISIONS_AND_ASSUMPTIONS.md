# Decisions & Assumptions

## Decisions
| ID | Decision | Reason |
|---|---|---|
| D1 | PostgreSQL system of record; no SQLite | Concurrency, audit trigger, multi-user |
| D2 | LangGraph orchestration | Stateful cycles, HITL interrupts |
| D3 | Guard = deterministic code | Prompts insufficient |
| D4 | NetworkX before Neo4j | Add only if measured need |
| D5 | Governance sprint (S1) before any AI conversation | Legal/evidence risk |
| D6 | 2 live messaging + 2 e-commerce test sites; rest honest-status | Truthful scope |
| D7 | Internet zone separate from P2 | Air-gap integrity |
| D8 | React 19 + TS + Tailwind + shadcn/ui, FastAPI | Default stack |

## Assumptions
- Demo uses synthetic data, test accounts, consenting participants.
- Platform capabilities may change; verified at build time.
- Targets (99.5%, 50 conversations, 10 s) are baselines [Guessing] until load-tested.
- 0.85 semantic threshold is a test start, not truth.

## Source conflicts
Blueprint says "Neo4j / NetworkX": resolved → NetworkX first. Blueprint mentions "approved hosted model": resolved → local first, hosted after review.

## Open (blockers before pilot)
| ID | Question | Owner | Blocks |
|---|---|---|---|
| OD-01 | Legal Cell approval of AI-assisted engagement model | Legal Cell | Real engagement |
| OD-02 | Written sanction per case; who approves | Department | Engagement workflow |
| OD-03 | Approved identity/disclosure approach | Legal / Ops | First-contact design |
| OD-04 | Test accounts + platform permissions provisioned | Sponsor / Admin | Live demo |
| OD-05 | Which platforms permit required ops per account type | Integration owner | Connector scope |
| OD-06 | Hosting region + LLM deployment | IT / Security | Deployment |
| OD-07 | Retention, disclosure, deletion rules | Legal / Records | Evidence storage |
| OD-08 | Cross-case comparison authorised; for which roles | Dept / Legal | Correlation scope |
| OD-09 | Allowed attachment types | Security / Ops | Evidence workflow |
| OD-10 | Incident process for illegal/harmful content | Security / Ops | Pilot readiness |
| OD-11 | Evidence export format + signing | Legal / Forensics | Reports |
| OD-12 | API cost/tier limits (esp. X) | Procurement / Admin | Connector planning |
