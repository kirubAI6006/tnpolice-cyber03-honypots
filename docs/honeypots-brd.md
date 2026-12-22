# BRD: Interactive Honeypots & Suspect Profiling (P3)

Consolidated from source files. Authoritative requirement text: [Project_3_Interactive_Honeypots_BRD_and_Implementation_Plan.md](Project_3_Interactive_Honeypots_BRD_and_Implementation_Plan.md) (FR-001…FR-092). Open items in [docs/DECISIONS_AND_ASSUMPTIONS.md](docs/DECISIONS_AND_ASSUMPTIONS.md).

## 1. Problem
Suspects hide behind fake identities on WhatsApp, Telegram, Instagram, Messenger, X and fraudulent shopping sites. IOs switch between apps, miss or mis-record disclosed identifiers (UPI, phone, bank, wallet, URL), fail to spot the same identifier across conversations, mix evidence with notes, and spend long on reports.

## 2. Solution
Web platform (internal network) with: connector layer, case + engagement authorisation workflow, deterministic server-side Guard, LangGraph multi-agent engine (conversation, extraction, correlation, profiling), evidence-linked profiles, unified investigator dashboard, append-only hash-chained audit, PDF/CSV/XLSX export with SHA-256 manifest.
Interpretation: demo = test accounts, consenting participants, authorised sites only. Real engagement needs separate legal, operational, platform approval.

## 3. Objectives & targets
| ID | Objective | Target |
|---|---|---|
| BO-01 | One dashboard for multi-platform conversations | Supported conversations visible in one inbox |
| BO-02 | Enforce engagement boundaries | 100% outbound pass Guard; 0 dispatch without allow |
| BO-03 | Extract indicators | Each links to source message ID |
| BO-04 | Cross-platform lead discovery | EXACT vs WEAK shown separately |
| BO-05 | No unsupported identity conclusion | 0 auto-merges |
| BO-06 | Evidence integrity | Immutable raw + SHA-256 + audit |
| BO-07 | Faster reports | PDF + CSV/XLSX from verified records |
| BO-08 | Extensible | New connector with no agent-logic change |
| Perf | Reply p95 < 10 s; kill switch < 5 s; 50 concurrent convos/node (pilot, validate) |

## 4. Users & roles
| Role | Can | Cannot |
|---|---|---|
| Investigating Officer (IO) | Case, draft scope, approve first message, pause/stop/takeover, edit extraction, accept/reject links, export | Manage credentials; approve own engagement unless authorised |
| Supervisor | Approve/revoke engagement, view cases, accept/reject links, export | Manage credentials |
| Analyst | Review indicators/correlations on assigned cases | Pause/takeover by default; send messages |
| Admin | Connectors, credentials, users, emergency stop, technical export | Read case content beyond limited support view; edit audit |
| Auditor | Read-only audit + export records | Any write |

Server-side RBAC + case-level authorisation. Hidden UI button ≠ access control.
Stakeholders: IO, Supervisor/ACP-DCP, Legal Cell, Analyst, Admin, Security Admin, Auditor, Sponsor, Dev Team.

## 5. Scope
**In:** case + suspect-lead input; engagement scope + approval; account connect; capability/status reporting; receive/send permitted messages; adaptive conversation within scope; extraction; exact/fuzzy/semantic correlation; profiles; MO analysis; dashboard + alerts; pause/stop/takeover; evidence preservation; PDF/CSV/XLSX; audit; extensible connectors; e-commerce test-site agent.
**Out:** unauthorised account access; bypass of login/OTP/CAPTCHA/rate limits; credential harvesting; payments; malware; unapproved real-suspect engagement in dev/demo; autonomous contact with new accounts; auto identity resolution/guilt; auto arrest/block/takedown; scraping against platform terms; treating AI claims as verified.

## 6. Governance gates (release prerequisite)
G1 sanction · G2 account authorisation · G3 boundary config · G4 first-contact approval · G5 autonomy window · G6 manual takeover · G7 evidence separation · G8 audit · G9 prohibited-action block · G10 demo ethics. Detail: [docs/GOVERNANCE_AND_GUARD.md](docs/GOVERNANCE_AND_GUARD.md).

## 7. Functional requirements (summary)
| Group | IDs | Key rule | Priority |
|---|---|---|---|
| Case & engagement | FR-001–010 | Approval ref before activation; scope change = re-approval; new identifiers = leads, never auto-contacted | Must |
| Connectors | FR-011–020 | Official APIs only; status truthful; SDKs only in connector pkgs | Must |
| Conversation | FR-021–033 | Per-conversation history; 1 question/turn; pause on risk; states active/paused/taken-over/completed/failed | Must |
| Extraction | FR-034–047 | Source-linked; OBSERVED/CLAIMED/INFERRED; raw+normalised; corrections as new events | Must |
| Correlation | FR-048–056 | EXACT/WEAK labelled; semantic = Should; never auto-merge; ACCEPT/REJECT kept; case-scoped | Must |
| MO analysis | FR-057–061 | 7 fraud categories; AI suggestion pending verification | Must |
| Profiling | FR-062–070 | Evidence ref per claim; "investigative intelligence, not conclusive identity" | Must |
| Dashboard | FR-071–081 | AI vs human labels; pause/stop/takeover; restricted reason shown | Must |
| Evidence & reports | FR-082–092 | Raw separate from summaries; SHA-256 manifest; PDF + CSV/XLSX; unverified items included | Must |

Row-level mapping: [docs/sdlc/REQUIREMENTS_TRACEABILITY.md](docs/sdlc/REQUIREMENTS_TRACEABILITY.md).

## 8. Business rules
1 No engagement without valid sanction. 2 First outbound needs IO approval. 3 AI never edits its own scope. 4 Counterparty-supplied accounts/numbers = leads only. 5 Reactive, non-inducing conversation. 6 Hard-blocks enforced in code, not prompt. 7 Raw messages immutable. 8 Every fact cites source. 9 Shared indicator ≠ same person. 10 Connector status from health check. 11 Mock ≠ live. 12 Cross-case visibility only if permitted. 13 No real engagement before legal/platform/security approval.

## 9. Non-functional
| Area | Requirement |
|---|---|
| Availability | 99.5% in approved pilot, excl. platform outage |
| Reply latency | < 10 s p95 generation |
| Concurrency | 50 conversations/node (validate) |
| Kill switch | Outbound stopped < 5 s |
| Safety | Zero dispatch without Guard allow |
| Security | Encrypted secrets, least privilege, TLS, encryption at rest |
| Audit | Append-only, hash-chain verifiable |
| Observability | Trace inbound → agent decision → Guard → dispatch |
| Extensibility | New connector, no core change |
| Accessibility | Keyboard nav, clear status labels |
| Localisation | English + Tamil evaluation |
| Recovery | Durable state; retry-safe, idempotent processing |
| Privacy | Minimisation, role-scoped access |

Targets are baselines; validate in pilot.

## 10. Architecture decisions
PostgreSQL = system of record (no SQLite). NetworkX first; Neo4j only if measured. LLM local (Ollama) in dev; hosted only after review (OD-06). Redis for queue/pub-sub. Detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## 11. Delivery
10 sprints × 2 weeks = 20 weeks baseline; legal/platform approvals start before engineering. Plan: [IMPLEMENTATION.md](IMPLEMENTATION.md).

## 12. Risks (top)
Platform ToS breach · legal challenge · unsafe AI reply · prompt injection · wrong correlation · evidence alteration · credential leak · browser SSRF · LLM hallucination · cross-case exposure · duplicate webhook · takeover race. Full table in source BRD §25; controls in [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md).

## 13. Acceptance
19-item checklist: [docs/TEST_AND_ACCEPTANCE_REPORT.md](docs/TEST_AND_ACCEPTANCE_REPORT.md). Release decision: no real engagement until platform permissions, written sanction, Legal Cell review, security approval, evidence procedure in place.
