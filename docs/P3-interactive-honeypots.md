# P3: Agentic AI Interactive Honeypots for Cybercrime Suspect Identification & Profiling

## 1. Insight (read before anything else)

- The spec wants: live integration with Facebook Messenger, Instagram DM, WhatsApp, Telegram, X, plus adaptive e-commerce chat. Autonomous AI conversation. Cross-platform correlation. Evidence export.
- **Three hard constraints collide:**
  1. Platform APIs restrict who can be messaged, by whom, and with what automation. Personal-account automation is generally prohibited.
  2. Spec forbids bypassing auth, CAPTCHA, rate limits, messaging permissions.
  3. Spec demo uses test accounts and consenting participants only (Section D.3).
- **Honest answer:** P3 is buildable as an investigator-approved, platform-compliant engagement system on test and business accounts. It is not a tool to autonomously chase real suspects. Scope it that way or you ship something that is either non-compliant or non-functional.
- **Second truth:** a honeypot that the AI runs autonomously creates legal exposure: entrapment arguments, admissibility under BSA 2023, attribution risk (an AI reply in an officer's name). Legal Cell must approve the engagement policy before any live use.

**Confidence**
- Meta/WhatsApp/Telegram official APIs support business-style bots and messaging under policy: [Likely]. Personal DM automation: [Likely] not permitted. Verify current terms before design.
- Telegram Bot API and WhatsApp Business Cloud API are the most realistic first connectors: [Likely].
- X API cost and tier for DM access: [Guessing]. Check current pricing.
- Autonomous conversation quality (non-scripted, stays in bounds): [Guessing]. Needs red-team evaluation.

## 2. BA view

### Actors
| Actor | Goal |
|---|---|
| Investigator | Create case, approve engagement, review, intervene |
| Approver (supervisor) | Authorise scope and objective before engagement |
| Analyst | Verify extractions and cross-platform matches |
| Admin | Connector credentials, platform config, audit export |

### Core flows
1. **Case + scope:** investigator defines objective, permitted topics, max turns, allowed accounts, escalation triggers. Approver signs off.
2. **Connect:** authorised account linked via official OAuth/bot token. Status: Connected / Restricted / Pending Approval / Error.
3. **Engage:** initial message (outbound only where platform permits) or passive intake of permitted inbound messages.
4. **Converse:** AI replies within scope; extracts indicators; updates plan; pauses on triggers.
5. **Intervene:** investigator views, takes over, pauses, or kills automation.
6. **Correlate:** cross-platform matches shown with exact vs weak match labels; investigator accepts or rejects.
7. **Report:** evidence bundle with hashes, PDF report, CSV/XLSX records.

### Acceptance criteria (examples)
- Any action outside approved scope is blocked and requires fresh approval (test: new phone number introduced by suspect → no auto-add).
- Every extracted identifier links to message ID and carries label: Observed / Claimed / Inferred.
- Kill switch stops outbound within 5 s.
- Connector without valid credentials shows Error, never Connected.
- Correlation never auto-merges identities; only "shared identifier" edges.

### Scope boundaries
- In: approved test accounts, consenting participants, authorised test websites, approved live engagements where platform and legal approval exist.
- Out: credential harvesting, OTP solicitation, CAPTCHA solving, malware delivery, payment execution, unsupervised engagement with real suspects.

## 3. Architecture

```
Investigator UI (Angular standalone, ag-Grid conversation list, ag-Charts link graph)
        │
API Gateway (FastAPI) ── Approval service ── Scope policy engine (OPA or code rules)
        │
Orchestrator (LangGraph-style state machine, durable state in Postgres)
  ├── Conversation Agent     (reply generation, context, follow-up choice)
  ├── Extraction Agent       (indicators + source message link + label)
  ├── Correlation Agent      (exact vs weak match, cross-case)
  ├── Profiling Agent        (evidence-linked profile, report draft)
  └── Guard / Policy Agent   (scope check before every send; pause triggers)
        │
Connector layer (common interface)
  ├── telegram_bot      ├── whatsapp_cloud    ├── messenger (if permitted)
  ├── instagram_dm (if permitted) ├── x_dm (tier-dependent) ├── web_chat (test sites)
        │
Evidence store (append-only, hash chain)   Queue (Redis)   PostgreSQL + pgvector
```

### Connector interface (contract)
```python
class PlatformConnector(Protocol):
    name: str
    def status(self) -> ConnectorStatus          # Connected | Restricted | Pending | Error
    def connect(self, auth: AuthRef) -> None      # secrets from vault, never in code
    def receive(self) -> Iterable[InboundMsg]     # webhook or poll
    def send(self, conv_id: str, text: str, meta: SendMeta) -> SendResult
    def history(self, conv_id: str, since: datetime | None) -> list[Msg]
    def capabilities(self) -> set[Capability]     # outbound_allowed, attachments, ...
    def errors(self) -> list[PlatformError]
```
Agents never import platform SDKs. Only connectors do.

### Scope policy (enforced before every outbound message)
```yaml
engagement:
  id: ENG-2026-001
  approved_by: <approver_id>
  objective: "Identify payment instruction source on test site"
  allowed_accounts: [test_tg_01, test_wa_01]
  allowed_topics: [product_info, payment_method, delivery]
  max_turns: 40
  max_duration: 72h
  forbidden: [request_password, request_otp, share_link_external]
  escalate_if: [new_phone_number, threat_language, legal_question, unknown_platform_request]
```
Guard rejects any send that violates this policy and logs the rejection.

### Data model (core)
- `engagement(id, case_id, objective, scope_json, approved_by, status, created_at)`
- `connector_account(id, platform, handle, status, auth_ref, capabilities)`
- `conversation(id, engagement_id, platform, external_conv_id, status)`
- `message(id, conv_id, direction, external_msg_id, text, ts, delivery_status, raw_ref)`
- `ai_action(id, conv_id, agent, decision, rationale, ts)`
- `indicator(id, message_id, type, value, label[observed|claimed|inferred], confidence)`
- `correlation(id, a_ref, b_ref, match_type[exact|weak], basis, verdict[pending|accepted|rejected])`
- `profile(id, subject_ref, version, payload, verification_status)`
- `audit_log(...)` append-only, includes every AI and human action

### Agent design notes
- Conversation Agent: LLM with scope in system prompt, but **enforcement is in Guard**, not the prompt. Prompt-only rules fail under adversarial replies.
- Extraction Agent: NER + regex + LLM JSON output; each item must reference a message_id; drop items without a source.
- Correlation Agent: deterministic first (exact string / normalised phone / hash of wallet), LLM only for weak similarity narratives.
- Profiling Agent: template-driven report; every sentence cites indicator IDs.
- Agents communicate via typed messages on a state graph, not free-text chatter. Makes replay and audit possible.

## 4. Non-functional requirements

| Area | Target |
|---|---|
| Latency | Reply generation < 10 s p95 |
| Throughput | 50 concurrent conversations per node (pilot) |
| Safety | Kill switch < 5 s; zero outbound without Guard pass |
| Security | Vault for tokens; per-account encryption; network egress allowlist for connectors |
| Compliance | Platform ToS check in CI (connector capability matrix reviewed each release) |
| Observability | Trace per conversation turn: input → agent decisions → guard result → output |

## 5. Deployment implications

- **Requires internet** and public webhook endpoints (TLS, fixed domain). Conflicts with P2 offline box. Separate host, separate network zone.
- Secrets: vault (HashiCorp or cloud KMS in approved region). Not env files.
- Data residency: check where platform webhooks terminate and where LLM runs. If hosted LLM is used, legal approval and data minimisation required. Prefer local model.
- Webhook signature verification on every connector.

## 6. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Platform bans business account | Loss of channel | Use approved business accounts; rate-limit; comply with templates |
| Entrapment / admissibility challenge | Case collapse | Legal approval, clear disclosure logic, human approval for escalations |
| AI reply misstates investigator authority | Legal and reputational | Fixed disclosure rule in Guard; no impersonation of officers |
| Attribution error (same person, two accounts) | Wrong suspect | Exact vs weak labels; no auto-merge |
| LLM steers conversation out of scope | Policy breach | Guard enforcement; max_turns; topic allowlist; adversarial tests |
| Credentials leaked | Critical | Vault, rotation, least-scope tokens, no logs |

## 7. Project plan (16-20 weeks, phased)

| Phase | Weeks | Deliverable |
|---|---|---|
| 0 Legal + platform review | 1-3 | Engagement policy memo, connector capability matrix, test account request |
| 1 Core | 4-6 | Scope engine, Guard, state graph, audit, evidence store |
| 2 Connectors | 7-10 | Telegram bot + WhatsApp Cloud API (test accounts); web_chat for test site |
| 3 Agents | 11-13 | Conversation, extraction, correlation with exact/weak labels |
| 4 UI + controls | 14-15 | Dashboard, takeover, pause, approve correlation |
| 5 Report + evidence | 16 | PDF/CSV/XLSX export, hash verification tool |
| 6 Red team + UAT | 17-18 | Adversarial conversations, scope-breach tests |
| 7 Pilot readiness | 19-20 | Runbook, SOP, approval workflow training |

**Demo minimum (spec Section E):** two live messaging platforms, two adaptive test e-commerce sites, autonomous unexpected-info response, extraction with source links, cross-platform match, pause and approve/reject, report export. Others: connector code + status + outstanding access requirements.

## 8. Start prompt

```
Role: Staff AI engineer, agentic systems, platform integrations, public-sector security.
Task: Scaffold P3 "Interactive Honeypots" as package `p3_honeypot` depending on `tn_core`.
Hard rules:
- Every outbound message passes Guard (scope, forbidden actions, turn limit, kill switch). Guard tested independently of the LLM.
- Connectors are the only code importing platform SDKs. Agents import the PlatformConnector interface only.
- No solicitation of passwords/OTP; no CAPTCHA handling; no auth bypass. Test that these return explicit refusal.
- Correlation never merges identities; exact vs weak match labels only.
- Connector without valid credentials reports Error, never Connected.
Deliver in order (stop after each for my approval):
1. Scope/Guard policy engine with YAML engagement spec + 30 unit tests (incl. forbidden actions and out-of-scope new identifier).
2. Connector interface + Telegram bot connector against a test bot only. Webhook signature verification. Tests with recorded fixtures.
3. Conversation state graph skeleton (no LLM yet): states, transitions, pause/resume persisted in Postgres.
Report per step: files, test output (actual run), platform-policy notes, open legal questions.
```

## 9. Open questions (blockers, not nice-to-have)

1. Legal Cell approval of an AI-run engagement model? If no, P3 becomes assisted-review only.
2. Which platforms the organisers will provision test accounts for?
3. Hosting region and LLM choice (local vs approved hosted).
4. Who is the accountable officer for each engagement, and how is authority disclosed in messages?
5. Retention and disclosure rules for captured conversations (DPDP Act 2023 applicability to the state; verify exemptions with Legal Cell).
