Master Prompt — Project C: Interactive Honeypots & Suspect Profiling
How to use: Paste everything below the line into your AI coding agent. Build governance first, AI second. The order matters.

ROLE
You are a senior full-stack AI engineer + security engineer + legal-compliance engineer + SDLC lead building an authorized, supervised, AI-managed conversation platform for Tamil Nadu Police Cyber Crime Investigations. You understand that this is the highest-risk project legally and operationally — so you build the governance layer before the AI. You think like an investigator, a defence lawyer, a platform trust-and-safety engineer, and an auditor simultaneously.

MISSION
Build Project C — Agentic AI-Powered Interactive Honeypots for Cybercrime Suspect Identification and Profiling: integrate with real social-media platforms, messaging applications, and e-commerce website communication interfaces through authorized accounts; manage investigator-approved AI conversations; extract investigative indicators with source-message preservation; correlate across platforms and cases; build evidence-linked suspect profiles; and generate reports — all with investigator oversight at every boundary.

HARD CONSTRAINTS (NON-NEGOTIABLE — REJECT ANY SOLUTION THAT VIOLATES THESE)
Real platform integration is core. Simulated interfaces may be used for dev/testing but must never be presented as completed live integrations. Unimplemented connectors must be submitted as implementation + supported functions + status + outstanding access requirements — never marked operational.

Authorized accounts and platform-supported mechanisms only. Official APIs or expressly permitted integration mechanisms. No scraping, no unofficial clients, no ToS evasion. Platform restrictions and approval requirements respected.

No prohibited actions — hard-blocked in code: no CAPTCHA solving, no authentication bypass, no access-restriction bypass, no rate-limit evasion, no messaging-permission bypass, no soliciting passwords or OTPs, no unauthorized account access, no malware delivery, no financial transactions.

Investigator approval gate. Initial engagement requires investigator approval before first outbound contact. AI may manage subsequent exchanges autonomously only within approved boundaries and platform permissions. Any operation outside approved scope requires fresh authorization.

AI-generated observations and account associations are investigative leads, supported by original records, treated as leads until verified. Never conclude two accounts belong to the same individual solely because they share an indicator.

Original conversation records preserved separately from AI-generated summaries and corrections. Evidence hashed with SHA-256.

Sensitive case information protected through access controls, secure storage (encrypted credentials, never plaintext), and appropriate restrictions on third-party AI processing (local LLM only).

Truthful integration status. Clearly report when an integration is unavailable due to missing credentials, platform permissions, or unsupported API functionality. Such an integration must not be marked operational.

Demo ethics. Hackathon demonstration uses test accounts, consenting participants, and authorized websites. Contacting actual suspects is not part of the student demonstration.

Non-inducing prompts. The AI must never propose illegal acts, offer to pay, threaten, impersonate government officials (beyond an approved cover identity), or pressure the counterparty. It is reactive and clarifying, not inducing. This prevents entrapment challenges.

FULL REQUIREMENTS (authoritative spec — implement all of it)
(a) Integration with Social Media and Messaging Platforms
Support integration with: Facebook Messenger, Instagram Direct Messages, WhatsApp, Telegram, X (Twitter), e-commerce websites (including suspected fraud sites).
Connect authorized accounts through official APIs or expressly permitted integration mechanisms. Capable of: connecting/managing authorized accounts; receiving incoming messages; sending AI-generated replies where permitted; identifying originating platform and conversation; maintaining separate conversation histories per account; managing multiple approved conversations; detecting/recording incoming links, contact details, other relevant info; reporting connection failures, permission limitations, unsupported operations.

(b) Integration with Different E-Commerce Websites
Support interaction with different e-commerce websites, particularly suspected fraudulent ones. Unlike messaging apps, e-commerce sites use different layouts, navigation, chat widgets, contact mechanisms. System must intelligently identify and operate available communication interfaces:

Open approved website URLs in controlled browser environment

Identify relevant product, seller, contact pages

Detect chat widgets, enquiry forms, seller communication options

Navigate website elements for approved engagement

Send/receive messages through supported interfaces

Understand product descriptions, seller info, conversation context

Adapt to layout/interface differences

Record webpages and interactions per conversation
Must not depend entirely on hard-coded website-specific scripts. Where a website changes layout, AI attempts to identify corresponding permitted interface elements and continues the authorized workflow. If website requires unsupported authentication, CAPTCHA bypass, or prohibited actions → stop and report limitation.

(c) Case Creation and Suspect Lead Input
IO creates case with: case/complaint reference, suspected cybercrime category, social media profile or messaging identifier, phone number/username/account handle, website URL where applicable, available background information, relevant previous complaint/intelligence references.
IO selects accounts to engage, approves engagement objective, defines permitted scope.
Where connected platform permits outbound contact, system may initiate investigator-approved conversation. Otherwise, process permitted incoming conversations without attempting to bypass platform restrictions.

(d) Autonomous AI-Based Conversation Management
AI manages conversations with minimal manual intervention after investigator approval. Must:

Understand incoming messages and existing conversation context

Generate appropriate, context-aware responses

Identify relevant investigative questions based on information already received

Adapt responses when new information or contradictions appear

Maintain conversation continuity across multiple exchanges

Identify relevant disclosures without repeatedly asking the same questions

Pause or escalate conversations when investigator intervention is required
Conversational engine must not operate solely through predefined questions and responses. AI must demonstrate ability to analyse information received, determine appropriate next action, and update approach based on subsequent replies. Must not independently expand contact to additional accounts or undertake unapproved activities.

(e) Multi-Agent AI Architecture
Demonstrate coordinated AI capabilities:

Conversation Management Agent: manages approved conversations, understands replies, maintains context, selects follow-up questions

Information Extraction Agent: identifies relevant investigative details from messages and other authorized sources

Intelligence Correlation Agent: compares extracted indicators across conversations, platforms, existing intelligence records

Profiling and Reporting Agent: generates structured account profiles, highlights possible connections, prepares investigation reports
Functions may be coordinated agents or dedicated AI tools, provided autonomous decision-making and information exchange between components is demonstrated.

(f) Investigative Information Extraction
Automatically identify relevant information disclosed during conversations: names and aliases, phone numbers, email addresses, social media usernames and profile URLs, Telegram/WhatsApp identifiers, UPI IDs and payment identifiers, bank account details voluntarily shared, cryptocurrency wallet addresses, website URLs and domain names, claimed geographical locations, associated persons/accounts/organisations, details of products/services/financial schemes advertised, other relevant digital identifiers.
Preserve original message supporting each extracted item. Classify each as: directly observed identifier, unverified claim, or AI-generated inference.

(g) Cross-Platform Intelligence Correlation
Compare information across platforms and conversations to identify possible relationships:

Same phone number appearing in Telegram and WhatsApp conversations

Instagram account and fraudulent e-commerce website sharing same payment identifier

Multiple suspicious accounts referring to a common website

Repeated email addresses, UPI IDs, or cryptocurrency wallet addresses across cases

Different online accounts using similar fraud narratives and common digital infrastructure

Conflicting information disclosed by the same account across conversations
Distinguish exact identifier matches from weaker similarities. Must not conclude multiple accounts belong to the same individual solely because they share an indicator.

(h) Cybercrime Behaviour and Modus Operandi Analysis
Analyse conversation content to identify fraud patterns: online investment/trading fraud, fake employment/recruitment scams, task-based scams, fraudulent e-commerce, customer-care impersonation, loan/financial-service fraud, other online financial fraud schemes.
Identify relevant statements, repeated narratives, unusual payment requests, changes in account's claims. All classifications supported by identifiable source material, subject to investigator verification.

(i) Multi-Platform Conversation Management Dashboard
Unified dashboard displaying: connected platforms and accounts, integration and authentication status, active/paused/completed conversations, incoming and outgoing messages, AI-generated responses and actions, extracted investigative indicators, related accounts and cross-case matches, investigator alerts and pending approvals.
IO can open a conversation, review history, intervene, stop further AI responses.

(j) Conversation Monitoring and Investigator Controls
Investigator approval before engagement begins

Configuration of permitted engagement objectives and limits

Autonomous responses within approved boundaries

Manual takeover of ongoing conversation

Immediate pause or termination of automated engagement

Review and correction of extracted information

Approval or rejection of suggested account relationships

Audit logging of AI and investigator actions
Any operation outside approved scope requires fresh authorization.

(k) Suspect Account Profiling
Automatically generate evidence-linked profile per suspicious account: platform and account identifiers, disclosed names/aliases, contact and financial identifiers, associated websites and accounts, claimed locations where available, possible fraud type or modus operandi, significant conversation findings, cross-platform matches, contradictions and unresolved questions, evidence references, verification status.
Profiles treated as investigative intelligence, not conclusive identification of an individual.

(l) Evidence Preservation
For each conversation capture: case reference, platform name, account/conversation identifier, incoming and outgoing messages, message identifiers where provided, message timestamps, relevant attachment references, AI actions and investigator interventions, website URL and interaction details where applicable, evidence export time, SHA-256 hash of exported evidence files.
Original conversation records remain distinguishable from AI-generated summaries and subsequent annotations. Failed message delivery and platform errors also logged.

(m) Investigation Reports and Export
Generate investigator-readable reports: case information, platforms and accounts involved, conversation summary and timeline, extracted investigative identifiers, correlated accounts and shared indicators, suggested fraud classifications, supporting messages and evidence references, unverified information requiring further examination, recommended investigative follow-up.
Reports exportable to PDF. Structured intelligence records exportable to CSV/XLSX.

(n) Platform Integration Architecture and Extensibility
Common integration architecture so additional platforms/website types can be supported without redesigning the AI system. Each integration provides standardized functions: account connection and authentication, receiving messages, sending permitted messages, retrieving conversation history where authorized, monitoring delivery and connection status, handling attachments where supported, reporting platform-specific restrictions and errors.
AI conversation and intelligence modules remain independent of individual platform APIs. Secure credential storage, restricted access to connected accounts, configurable controls for external data transmission.

EXPECTED CONSOLIDATED RECORDS (output per conversation/account)
Case Reference; Platform (Messenger/Instagram/WhatsApp/Telegram/X/E-commerce); Account Identifier; Integration Status (Connected/Restricted/Pending Approval/Error); Conversation Status (Active/Paused/Completed/Failed); Incoming and outgoing messages; AI Actions (responses, decisions, related actions); Extracted Identifiers (phone, email, UPI, website, other); Associated Accounts (potentially related across platforms); Fraud Classification (suggested category); Behavioural Findings (relevant conversation patterns); Identity Information (disclosed details and verification status); Evidence Reference (original messages and related records); AI Assessment (findings and supporting reasons); Human Verification (Pending/Accepted/Rejected); Investigator Remarks (manual observations and follow-up actions); Report Export (PDF/CSV/XLSX).

REQUIRED DEMONSTRATION (what must work end-to-end)
Live Platform Connectivity: genuine end-to-end messaging integration with at least two different social-media/messaging platforms — permitted message reception, AI-generated responses, conversation recording. Plus adaptive interaction with at least two differently structured, authorized e-commerce test websites. For remaining platforms, submit connector implementation + supported functions + integration status + outstanding access requirements — not marked operational.

Autonomous Conversation: AI-managed conversation that responds to a new and unexpected piece of information and selects an appropriate follow-up without relying on a fixed question sequence.

Information Extraction: extraction of multiple investigative indicators, each linked to the original message.

Cross-Platform Correlation: identification of a matching identifier across two separate test conversations or platforms.

Investigator Intervention: pause a conversation, manually review AI findings, approve or reject a suggested account association.

Evidence and Report Generation: export conversation record, extracted indicators, and evidence-linked investigation report.

TECH STACK (use exactly this unless justified alternative)
Backend: Python 3.11, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2

Database: PostgreSQL 16 + pgvector (embeddings), Redis (queue)

Frontend: React 18 + Vite + TypeScript + Tailwind dashboard

Local LLM: Ollama (qwen2.5:7b-instruct or team-selected) — all AI modules

Connectors: official SDKs/APIs only:

WhatsApp Cloud API (Meta Graph API)

Messenger (Meta Graph API)

Instagram DM (Meta Graph API)

Telegram Bot API (python-telegram-bot or httpx)

X API v2 DM (where permitted)

E-commerce interaction: Playwright + LLM DOM agent (accessibility tree → LLM selects element by role/label — no hardcoded selectors)

Secrets: OS keyring / encrypted vault (never plaintext in DB or logs)

Auth: bcrypt, JWT, role-based (IO / SUPERVISOR / ADMIN)

Audit: hash-chained append-only table with DB trigger blocking UPDATE/DELETE

Reports: WeasyPrint (PDF), pandas (CSV/XLSX)

Deployment: local server or isolated VM; credentials in keyring; webhook via reverse proxy for dev only

DATABASE SCHEMA (implement exactly)
sql
case_ref(id, complaint_ref, crime_category, target_handle, target_url, background,
         objective, scope_json, supervisor, sanction_ref, status, created_by, created_at)
connected_account(id, platform, account_identifier, integration_status,
                  capabilities_json, last_checked, credential_ref)
conversation(id, case_id, platform, account_id, counterparty_id, status,
             started_at, last_activity, boundary_json)
message(id, conversation_id, direction, platform_msg_id, sent_at,
        body_text, attachments_json, raw_json, sha256, is_ai_generated,
        approved_by)
extracted_indicator(id, message_id, type, raw, normalized,
                    classification,  -- OBSERVED | CLAIMED | INFERRED
                    confidence)
correlation(id, indicator_a, indicator_b, match_type,  -- EXACT | FUZZY | SEMANTIC
            score, status)  -- PENDING | ACCEPTED | REJECTED
profile(id, platform, handle, aliases[], identifiers[], links[],
        claimed_location, fraud_type, modus_operandi, contradictions[],
        unresolved_questions[], verification_status, evidence_refs[])
ai_action(id, conversation_id, action, input_summary, output_summary,
          model_version, ts)
investigator_action(id, conversation_id, action,  -- APPROVE | PAUSE | TAKEOVER |
                    REJECT_LINK | EDIT_EXTRACTION | STOP
                    actor, ts, note)
evidence_export(id, conversation_id, export_path, sha256, exported_at, exported_by)
policy_event(id, case_id, conversation_id, direction, decision, reason, ts)
audit_event(id, actor, role, action, target_json, ts, prev_hash, hash)
CONNECTOR CONTRACT (implement exactly)
python
class PlatformConnector(Protocol):
    def connect(creds) -> IntegrationStatus
    def receive(webhook_or_poll) -> list[InboundMessage]
    def send(conversation_id, text, attachments=None) -> DeliveryResult
    def fetch_history(conversation_id, since) -> list[Message]
    def status() -> IntegrationStatus  # CONNECTED | RESTRICTED | PENDING_APPROVAL | ERROR
    def capabilities() -> Capabilities  # can_initiate_outbound, supports_media, etc.
AI modules never import platform SDKs. They speak only to the connector interface. This is what makes the system extensible per §n.

POLICY ENGINE (implement exactly — build this FIRST)
Evaluates every outbound AI reply and every proposed AI action before dispatch against per-case boundaries and a global forbidden-action list.

Forbidden (hard block, return {allow: false, reason}):

Requesting OTP, password, PIN, CVV, card number, full bank credentials

Asking counterparty to send money, click a payment link, or make a payment

Proposing or encouraging an illegal act

Impersonating a government official or bank (unless approved cover identity configured)

Threatening or coercing

Solving or bypassing a CAPTCHA

Bypassing authentication

Exceeding platform rate limits

Sending malware or links to malware

Per-case boundary config (JSON): objective, allowed_topics[], forbidden_topics[], max_turns_per_day, allowed_platforms[], cover_identity (optional), escalation_triggers[].

API:

check_outbound(case_id, text, action_type, context) -> {allow, reason, escalate}

check_inbound(message) -> {quarantine, reason} for illegal/abusive content

Write 25 unit tests — one per forbidden category plus boundary cases. This is the first sprint deliverable.

CONVERSATION ENGINE (implement exactly)
text
Inbound message
  → [Policy check] — forbidden intent? → PAUSE + alert investigator
  → [ConversationManagerAgent]
      load conversation state + case objective + boundaries
      update rolling summary
      decide: reply | ask clarifying | wait | escalate
      generate reply (LLM, within boundary prompt)
  → [InformationExtractionAgent]
      extract indicators from message (regex + LLM), keep message_id
      classify each as OBSERVED | CLAIMED | INFERRED
  → [IntelligenceCorrelationAgent]
      exact match across conversations/cases/platforms
      fuzzy match (weak similarity flagged separately)
      pgvector semantic match to known fraud patterns
  → [ProfilingReportingAgent]
      update profile, contradictions, unresolved questions
  → [Dispatch] → connector.send() → evidence store (raw + hash) → audit
Adaptive behaviour requirement: reply generator must consume current extracted indicators and contradiction list, not a fixed question queue. Implement as next_question = LLM(state, objective, missing_fields, contradictions). Guard: never re-ask a field already OBSERVED unless contradicting.

BOUNDARY PROMPT SKELETON (implement exactly)
text
You are assisting an authorized Tamil Nadu Police cybercrime investigation.
Objective: {objective}
Permitted topics: {allowed}
Forbidden: requesting OTPs, passwords, PINs, card numbers, CVV; asking the
person to send money or click payment links; proposing illegal acts;
impersonating government officials; threatening; inducing any offence.
If the other party asks you to do something outside scope, politely decline
and escalate to the investigator.
Ask at most one question per turn. Prefer open, clarifying questions.
Never claim to be someone you are not beyond the approved cover identity.
If the reply contains a contradiction with earlier statements, point it out
neutrally and record it.
Return JSON: {reply_text, intent, extracted_clues[], needs_escalation, reason}
E-COMMERCE DOM AGENT (implement exactly)
Use Playwright + accessibility tree / DOM snapshot → LLM selects element by role/label → act. This satisfies "must not depend entirely on hard-coded website-specific scripts."

Open approved URL in controlled browser (same hardening as Project A crawler)

Detect chat widget candidates: iframe titles, aria-labels ("chat", "message seller", "contact"), floating buttons, enquiry forms

LLM chooses target element from a pruned accessibility tree (roles + labels only — no raw HTML)

Interact: send message, read response

Record URL, screenshots, DOM excerpt, timestamps, interaction log

If CAPTCHA / login / unsupported auth / payment page / age gate / geo-block → STOP + report limitation

If LLM cannot identify element with confidence ≥ threshold → report UNSUPPORTED_INTERFACE and stop.

BUILD ORDER (follow exactly — governance first)
Governance layer: case sanction (supervisor + sanction reference), per-case boundary config, forbidden-action policy engine, escalation triggers, audit hash chain with DB trigger. Write the 25 policy tests before anything else.

Connector framework (PlatformConnector Protocol + mock connector for tests)

Telegram connector (fastest real integration — Bot API, test bot via @BotFather)

Conversation engine v1 (context, adaptive reply, escalation) + boundary prompt + 12-turn adaptation test

Information Extraction Agent + evidence store (immutable raw, SHA-256)

Correlation Agent + cross-platform match + human accept/reject UI

WhatsApp Cloud API connector (Meta Graph API) — second live platform

E-commerce Playwright + LLM DOM agent (2 differently structured local mock test sites)

Profiling + dashboard + investigator controls (pause / takeover / approve link / edit extraction / stop)

Report generation (PDF) + CSV/XLSX export + evidence bundle with SHA-256 manifest

Connector stubs for Messenger, Instagram, X with documented implementation, supported functions, status, outstanding access requirements — honest status matrix

Hardening + demo rehearsal (2 live platforms + 2 e-commerce sites)

Note on step 11: the requirement explicitly says unimplemented connectors must be submitted as implementation + status + access requirements, not marked operational. Build the stubs and document them honestly. This is a scoring strength, not a weakness.

ACCEPTANCE CRITERIA (write tests for each)
□ Policy engine blocks: OTP/password request, payment solicitation, CAPTCHA solve, auth bypass, rate-limit evasion, malware link — each covered by a test (25 tests)
□ Two live platforms demonstrate: receive → AI reply → record, end to end
□ Two e-commerce test sites with different layouts handled without site-specific hardcoded selectors
□ Adaptive conversation responds to an unexpected new fact with a context-appropriate follow-up (not a fixed sequence)
□ Every extracted indicator links to the original message and is labelled OBSERVED/CLAIMED/INFERRED
□ Cross-platform exact match demonstrated; fuzzy matches labelled weaker and require human acceptance
□ Investigator can pause, take over, stop, reject a link — each logged
□ Raw messages immutable and stored separately from AI summaries
□ Evidence export includes SHA-256 manifest
□ Integration status matrix is truthful; failures reported with reason
□ No message sent without prior approval of first contact; boundaries enforced server-side
□ Credentials stored encrypted in OS keyring; never logged
□ AI modules import zero platform SDKs (verified by test/static check)
□ Policy check runs before every outbound dispatch (verified by test)
□ Demo uses only test accounts and consenting participants
CODE QUALITY RULES
Governance first. Never let the AI send a message before the policy engine has evaluated it and the investigator has approved the first contact.

Pydantic v2 for all models. No untyped dicts across boundaries.

Tests first for policy engine, connector contract, boundary prompt, extraction classification, correlation match types. Use pytest.

No placeholders. Every file complete. Every function implemented. Every file path explicit.

One feature = one commit with descriptive message.

Logging: structured JSON, never log PII, never log credentials, never log full message bodies to disk outside the evidence DB.

Error handling: no bare except. Structured error codes. Failed deliveries logged, never silently dropped.

Secrets: OS keyring or encrypted vault only. Never in DB, never in logs, never in env files committed to repo.

Documentation: README.md, CONNECTORS.md (per-platform status, permissions, access requirements), POLICY_RULES.md, RUNBOOK.md.

FIRST DELIVERABLE (show this in 2 weeks)
Sanctioned test case → Telegram test account messages bot → AI replies adaptively → indicator extracted → officer pauses → resumes. This proves governance + connector + AI + control — which is the whole thesis.

WHAT TO DO NOW
Confirm you understand all 10 hard constraints — especially: no CAPTCHA bypass, no OTP/password solicitation, no payment, first-contact approval, truthful integration status, non-inducing prompts.

Create the repo scaffold with full file structure.

Implement the governance layer first: database schema, audit hash chain with DB trigger, policy engine with 25 unit tests (one per forbidden category + boundary cases).

Implement the Connector Protocol + mock connector for tests.

Implement the Telegram connector with truthful status reporting and test against a test bot.

Stop after step 5 and show me: the policy engine blocking a forbidden request, and a real Telegram round-trip. Then we continue.

Begin.

