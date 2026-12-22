# Project 3: Agentic AI-Powered Interactive Honeypots for Cybercrime Suspect Identification & Profiling

## 1. Project Insight & Operational Overview
Cybercriminals hide behind fake identities on WhatsApp, Telegram, Instagram, Facebook Messenger, X, and fraudulent e-commerce websites. Manually engaging multiple suspects across platforms to extract their UPI IDs, bank accounts, or phone numbers is slow and error-prone.

**What this system solves:** It is a **Multi-Agent AI Investigation Platform** that connects to authorized test/undercover accounts via official APIs and adaptive browser agents. Within strict, investigator-approved boundaries, it conducts realistic, context-aware conversations to elicit investigative clues, correlates indicators across platforms, and generates evidence-linked suspect profiles.

---

## 2. Recommended Tech Stack

| Layer | Recommended Technology | Rationale |
| :--- | :--- | :--- |
| **Multi-Agent Orchestration** | **LangGraph** (Python) | Ideal for stateful, cyclic multi-agent workflows with built-in Human-in-the-Loop (HITL) pause/resume and approval interrupts. |
| **Backend & Real-Time** | FastAPI + WebSockets + Redis (Pub/Sub) | Real-time streaming of incoming/outgoing messages and instant investigator manual takeover. |
| **Platform Connectors** | Official SDKs/APIs: **Telegram Bot/Client API**, **WhatsApp Cloud API**, **Meta Graph API** (IG/FB), **X API v2** | Standardized adapter pattern (`BasePlatformConnector`) so AI logic is completely decoupled from platform APIs. |
| **Adaptive E-Commerce Agent** | **Playwright** + Vision/DOM LLM Agent (e.g., `browser-use` pattern with local/authorized LLM) | Dynamically detects chat widgets, enquiry forms, and seller contact pages without brittle hardcoded CSS selectors. |
| **Database & Graph** | **PostgreSQL** (Messages, Evidence, Audit) + **NetworkX / Neo4j** (Cross-Platform Entity Graph) | Separates immutable raw message logs from AI inferences; powers cross-platform correlation. |
| **Frontend Dashboard** | React (Vite + Tailwind CSS) + Graph Visualization (`React Flow` or `Cytoscape.js`) | Unified multi-platform inbox, approval queues, instant "Pause AI / Take Over" button, and suspect profile viewer. |

---

## 3. Multi-Agent Architecture (High-Level Flow)

```text
[Authorized Platforms: Telegram, WhatsApp, Meta, X, E-Commerce Sites]
         │ (Standardized Connector Layer - Webhooks / Playwright)
         ▼
[Unified Message Bus & Immutable Evidence Store (PostgreSQL)]
         │
         ▼
[LangGraph Multi-Agent Core]
    ├──► 1. Conversation Management Agent: Reads context, adapts to new claims, drafts reply.
    │       └──► [HITL Guardrail]: Checks Investigator Boundaries -> Pause/Escalate if out-of-scope!
    ├──► 2. Information Extraction Agent: Extracts UPI, Phone, Bank, Crypto, URLs, Aliases.
    │       └──► Tags each as: [Directly Observed] | [Unverified Claim] | [AI Inference]
    ├──► 3. Intelligence Correlation Agent: Matches indicators across platforms & cases.
    └──► 4. Profiling & Reporting Agent: Builds Evidence-Linked Suspect Profile & PDF/CSV Exports.
         │
         ▼
[Investigator Unified Dashboard] ──► Approve Engagement | Live Monitor | Manual Takeover | Export
```

---

## 4. Phased SDLC Roadmap: How to Start Building

### Phase 1: Standardized Connector Architecture & 2 Live Platforms (Week 1)
1. **Abstract Connector Interface:** Define a Python abstract base class `PlatformConnector` with standard methods: `connect()`, `receive_message()`, `send_message()`, `get_status()`, `handle_attachment()`.
2. **Live Integrations (Minimum 2 for Demo):**
   * **Telegram:** Fastest to set up using official Bot API webhooks with authorized test accounts.
   * **WhatsApp Cloud API** (via Meta Developer Test Numbers) or **Meta Messenger/Instagram** test pages.
3. **Stub & Document Remaining Platforms:** Implement the connector classes for X, Instagram, and Facebook with clear status reporting (`Connected / Restricted / Pending Approval / Error`)—never mark unconfigured connectors as operational.

### Phase 2: Adaptive E-Commerce Browser Agent (Week 2)
1. **Controlled Browser Environment:** Set up Playwright to open authorized test e-commerce sites.
2. **Adaptive Element Detection:** Instead of hardcoding `#chat-btn`, extract the simplified Accessibility Tree / DOM of the page and ask the LLM to locate the product description, seller info, enquiry form, or live chat widget.
3. **Safety Stop:** If the agent encounters a CAPTCHA, login wall, or payment checkout, it must immediately halt, log the limitation, and notify the investigator.
4. **Demo Prep:** Build or spin up **two differently structured authorized mock e-commerce websites** (e.g., one with a popup chat widget, one with a seller enquiry form) to prove layout adaptability.

### Phase 3: Multi-Agent Core & Cross-Platform Correlation (Week 3)
1. **Conversation Agent:** Implement dynamic memory so the AI never repeats questions, spots contradictions in the suspect's story, and pivots naturally to elicit payment/contact details without using a rigid script.
2. **Extraction Agent:** Run structured extraction on every incoming message. Link every extracted item (UPI, Phone, URL, Alias) to the exact `message_id` and `timestamp`.
3. **Correlation Agent:** Build an entity-resolution service that flags exact matches (e.g., same UPI ID on Telegram and an E-Commerce site) separately from weaker narrative similarities, explicitly noting that shared indicators are leads, not conclusive proof of identity.

### Phase 4: Unified Dashboard, HITL Controls & Forensic Export (Week 4)
1. **Engagement Approval Gate:** Require the IO to create a case, define the engagement objective/limits, and click **Approve** before the AI sends its first message.
2. **Live Takeover Controls:** Add a prominent **"Pause AI & Take Over Manually"** toggle in the chat window so the IO can type directly into the connected platform.
3. **Evidence & Report Export:** Export conversation transcripts, extracted indicators, and suspect profiles to **PDF** and **CSV/XLSX**, generating a `SHA-256` hash of the exported evidence bundle. Keep original messages strictly separate from AI summaries.

---

## 5. Critical Guardrails & Acceptance Checklist
* **Strict Ethical & Legal Boundaries:** The AI must *never* solicit passwords/OTPs, bypass CAPTCHAs/rate limits, send malicious links, or execute real financial transactions.
* **Authorized Test Environment Only:** For development and hackathon demos, use **only** consenting test accounts and authorized mock e-commerce sites. Never engage real suspects during testing.
* **Scope Enforcement:** If a suspect tells the AI to "message my boss on this other number," the AI must **not** autonomously contact the new account—it must log the lead and request fresh investigator approval.