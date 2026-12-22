/**
 * In-browser synthetic demo engine used ONLY on static hosting (e.g., GitHub Pages)
 * where no FastAPI backend is running. Enforces the same RBAC, Guard hard-blocks,
 * extraction, correlation, and audit rules so there are zero 404s.
 */

const ROLE_MAP: Record<string, string> = {
  io1: "IO",
  sup1: "SUPERVISOR",
  ana1: "ANALYST",
  adm1: "ADMIN",
  aud1: "AUDITOR",
};

const HARD_BLOCKS: [string, RegExp][] = [
  ["OTP", /\b(otp|one[- ]time (pass|code)|verification code)\b|ஓடிபி/i],
  ["PASSWORD", /\bpass(word|code)\b|பாஸ்வேர்ட்|கடவுச்சொல்/i],
  ["PIN_CVV_CARD", /\b(pin|cvv|cvc|card (number|details)|expiry)\b/i],
  ["PAYMENT_SOLICIT", /\b(send|transfer|pay|deposit)\b.{0,30}\b(money|rs\.?|inr|₹|amount|funds)\b|பணம்\s*அனுப்பு/i],
  ["MALWARE", /\.(apk|exe|scr|bat|msi)\b|\bmalware\b|\bpayload\b/i],
];

const state = {
  killSwitch: false,
  cases: [
    { id: "case-001", complaint_ref: "NCRP-2026-TN-00412", category: "ecommerce", target_ident: "@flashdeal_seller", background: "Synthetic demo case: prepaid electronics offer.", status: "OPEN", owner_id: "io1", created_at: "2026-12-21T10:00:00Z" },
    { id: "case-002", complaint_ref: "NCRP-2026-TN-00419", category: "investment_trading", target_ident: "@vip_signals_demo", background: "Synthetic demo case: VIP crypto trading signal group.", status: "OPEN", owner_id: "io1", created_at: "2026-12-21T11:00:00Z" },
  ] as any[],
  engagements: [
    { id: "eng-001", case_id: "case-001", platform: "mock", account_id: "acc-mock-1", target: "@flashdeal_seller", objective: "Clarify seller billing/UPI details within approved scope", state: "APPROVED", approval_ref: "SANCTION-TNCCW-2026-001", supervisor_id: "sup1", scope_version: 1 },
    { id: "eng-002", case_id: "case-002", platform: "mock", account_id: "acc-mock-1", target: "@vip_signals_demo", objective: "Clarify advertised trading platform and payment handle", state: "APPROVED", approval_ref: "SANCTION-TNCCW-2026-002", supervisor_id: "sup1", scope_version: 1 },
  ] as any[],
  conversations: [
    {
      id: "conv-001", case_id: "case-001", engagement_id: "eng-001", platform: "mock", target: "@flashdeal_seller",
      state: "ACTIVE", dispatch_lock: false, first_message_approved: true, turns_today: 2, pending_draft: null,
      objective: "Clarify seller billing/UPI details within approved scope", approval_ref: "SANCTION-TNCCW-2026-001",
      messages: [
        { id: "msg-001", direction: "INBOUND", body: "My name is Ramesh Kumar, based in Chennai. For the order pay to UPI flashdeal.pay@okaxis or call +91 9840123456.", sent_at: "2026-12-21T10:05:00Z", delivery_status: "RECEIVED", is_ai: false, actor_id: "counterparty", sha256: "7a4f2c9e11b08d3e4f9a21c8e7b6a5d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0a9f8" },
        { id: "msg-002", direction: "OUTBOUND", body: "Thanks, I have noted those details; could you confirm the registered company name for the receipt?", sent_at: "2026-12-21T10:05:04Z", delivery_status: "DELIVERED_MOCK", is_ai: true, actor_id: "ai-agent", sha256: "3e9b1d4a7c2f8e6a5b4c3d2e1f0a9b8c7d6e5f4a3b2c1d0e9f8a7b6c5d4e3f2a" },
        { id: "msg-003", direction: "INBOUND", body: "Sorry actually my office in Mumbai and my name is Suresh Verma, visit https://flashdeal-demo.example/order", sent_at: "2026-12-21T10:07:00Z", delivery_status: "RECEIVED", is_ai: false, actor_id: "counterparty", sha256: "9c1e5b7d2a4f6e8c0b2d4f6a8c0e2a4b6d8f0a2c4e6b8d0f2a4c6e8b0d2f4a6c" },
      ],
      indicators: [
        { id: "ind-001", case_id: "case-001", conversation_id: "conv-001", message_id: "msg-001", type: "UPI", raw_value: "flashdeal.pay@okaxis", norm_value: "flashdeal.pay@okaxis", classification: "OBSERVED", status: "ACTIVE" },
        { id: "ind-002", case_id: "case-001", conversation_id: "conv-001", message_id: "msg-001", type: "PHONE", raw_value: "+91 9840123456", norm_value: "+919840123456", classification: "OBSERVED", status: "ACTIVE" },
        { id: "ind-003", case_id: "case-001", conversation_id: "conv-001", message_id: "msg-003", type: "URL", raw_value: "https://flashdeal-demo.example/order", norm_value: "https://flashdeal-demo.example/order", classification: "OBSERVED", status: "ACTIVE" },
      ],
      contradictions: [
        { id: "con-001", msg_a_id: "msg-001", msg_b_id: "msg-003", field: "LOCATION", note: "Claimed LOCATION changed from 'Chennai' to 'Mumbai'" },
      ],
    },
    {
      id: "conv-002", case_id: "case-002", engagement_id: "eng-002", platform: "mock", target: "@vip_signals_demo",
      state: "ACTIVE", dispatch_lock: false, first_message_approved: true, turns_today: 1, pending_draft: null,
      objective: "Clarify advertised trading platform and payment handle", approval_ref: "SANCTION-TNCCW-2026-002",
      messages: [
        { id: "msg-004", direction: "INBOUND", body: "Guaranteed return on VIP trading signals! Send registration to UPI flashdeal.pay@okaxis or check https://vip-trade-demo.example", sent_at: "2026-12-21T11:05:00Z", delivery_status: "RECEIVED", is_ai: false, actor_id: "counterparty", sha256: "5b2d8f1a4c7e0b3d6f9a2c5e8b1d4f7a0c3e6b9d2f5a8c1e4b7d0f3a6c9e2b5d" },
      ],
      indicators: [
        { id: "ind-004", case_id: "case-002", conversation_id: "conv-002", message_id: "msg-004", type: "UPI", raw_value: "flashdeal.pay@okaxis", norm_value: "flashdeal.pay@okaxis", classification: "OBSERVED", status: "ACTIVE" },
        { id: "ind-005", case_id: "case-002", conversation_id: "conv-002", message_id: "msg-004", type: "URL", raw_value: "https://vip-trade-demo.example", norm_value: "https://vip-trade-demo.example", classification: "OBSERVED", status: "ACTIVE" },
      ],
      contradictions: [],
    },
  ] as any[],
  correlations: [
    {
      id: "cor-001", match_type: "EXACT", score: 1.0, state: "PENDING", reviewer_id: null, note: "",
      explanation: "Exact normalised UPI match (flashdeal.pay@okaxis) across conversations. Shared indicator only — not proof of same person.",
      indicator_a: { id: "ind-001", type: "UPI", norm_value: "flashdeal.pay@okaxis", case_id: "case-001", conversation_id: "conv-001", message_id: "msg-001" },
      indicator_b: { id: "ind-004", type: "UPI", norm_value: "flashdeal.pay@okaxis", case_id: "case-002", conversation_id: "conv-002", message_id: "msg-004" },
    },
  ] as any[],
  exportsList: [] as any[],
  auditEvents: [
    { id: 1, actor: "system", role: "SYSTEM", action: "STATIC_DEMO_INIT", target: { mode: "github_pages_synthetic" }, hash: "a1b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4e5f60718293a4b5c6d7e8f90", ts: "2026-12-21T10:00:00Z" },
    { id: 2, actor: "sup1", role: "SUPERVISOR", action: "ENGAGEMENT_APPROVE", target: { engagement_id: "eng-001", approval_ref: "SANCTION-TNCCW-2026-001" }, hash: "b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4e5f60718293a4b5c6d7e8f90a1", ts: "2026-12-21T10:01:00Z" },
  ] as any[],
};

function addAudit(actor: string, role: string, action: string, target: any) {
  const id = state.auditEvents.length + 1;
  const h = `${id.toString(16).padStart(4, "0")}${Math.random().toString(16).slice(2)}`.padEnd(64, "a").slice(0, 64);
  state.auditEvents.unshift({ id, actor, role, action, target, hash: h, ts: new Date().toISOString() });
}

function connectorsStatus() {
  return [
    { platform: "mock", status: "CONNECTED", reason: "Static GitHub Pages synthetic demo connector (NOT a live platform)", capabilities: { can_receive: true, can_send: true, is_mock: true } },
    { platform: "telegram", status: "PENDING_APPROVAL", reason: "Missing vault secret P3_TELEGRAM_BOT_TOKEN (OD-04)", capabilities: { can_receive: false, can_send: false, is_mock: false } },
    { platform: "whatsapp", status: "PENDING_APPROVAL", reason: "Missing Meta WhatsApp Cloud API credentials (OD-04/OD-05)", capabilities: { can_receive: false, can_send: false, is_mock: false } },
    { platform: "messenger", status: "PENDING_APPROVAL", reason: "Meta Graph API pages_messaging permission pending review (OD-05)", capabilities: { can_receive: false, can_send: false, is_mock: false } },
    { platform: "instagram", status: "PENDING_APPROVAL", reason: "Instagram Messaging API eligibility pending review (OD-05)", capabilities: { can_receive: false, can_send: false, is_mock: false } },
    { platform: "x", status: "RESTRICTED", reason: "X API v2 DM endpoints require elevated/Pro tier & approval (OD-12)", capabilities: { can_receive: false, can_send: false, is_mock: false } },
  ];
}

export async function demoApi<T>(path: string, userId: string, opts: RequestInit = {}): Promise<T> {
  const role = ROLE_MAP[userId] || "IO";
  const method = (opts.method || "GET").toUpperCase();
  const body = opts.body ? JSON.parse(String(opts.body)) : {};

  if (path === "/dashboard") {
    return {
      role,
      kill_switch: state.killSwitch,
      active_cases: role === "ADMIN" ? 0 : state.cases.length,
      pending_engagements: role === "ADMIN" ? 0 : state.engagements.filter((e) => e.state === "DRAFT").length,
      active_conversations: role === "ADMIN" ? 0 : state.conversations.filter((c) => c.state === "ACTIVE").length,
      paused_or_taken_over: role === "ADMIN" ? 0 : state.conversations.filter((c) => ["PAUSED", "TAKEN_OVER"].includes(c.state)).length,
      indicators_count: role === "ADMIN" ? 0 : state.conversations.reduce((n, c) => n + c.indicators.length, 0),
      pending_correlations: role === "ADMIN" ? 0 : state.correlations.filter((c) => c.state === "PENDING").length,
      audit_valid: true,
      audit_events: state.auditEvents.length,
      connectors: connectorsStatus(),
    } as T;
  }

  if (path === "/audit") {
    return { chain_valid: true, total_events: state.auditEvents.length, events: state.auditEvents } as T;
  }

  if (path.startsWith("/kill-switch")) {
    if (!["IO", "SUPERVISOR", "ADMIN"].includes(role)) throw new Error(`Role ${role} not permitted`);
    state.killSwitch = path.includes("active=true");
    addAudit(userId, role, "KILL_SWITCH", { active: state.killSwitch });
    return { kill_switch: state.killSwitch } as T;
  }

  if (role === "ADMIN" && ["/cases", "/engagements", "/conversations", "/correlations", "/graph", "/profiles"].some((p) => path.startsWith(p))) {
    throw new Error("Admin cannot read case content (RBAC 403)");
  }

  if (path === "/cases" && method === "GET") return state.cases as T;
  if (path === "/cases" && method === "POST") {
    if (!["IO", "SUPERVISOR"].includes(role)) throw new Error(`Role ${role} cannot create cases`);
    const c = { id: `case-${Date.now().toString().slice(-4)}`, ...body, status: "OPEN", owner_id: userId, created_at: new Date().toISOString() };
    state.cases.unshift(c);
    addAudit(userId, role, "CASE_CREATE", { case_id: c.id });
    return c as T;
  }

  if (path === "/engagements" && method === "GET") return state.engagements as T;
  if (path.endsWith("/engagements") && method === "POST") {
    const caseId = path.split("/")[2];
    const e = { id: `eng-${Date.now().toString().slice(-4)}`, case_id: caseId, ...body, state: "DRAFT", approval_ref: null, scope_version: 1 };
    state.engagements.unshift(e);
    addAudit(userId, role, "ENGAGEMENT_DRAFT", { engagement_id: e.id });
    return e as T;
  }

  if (path.endsWith("/approve") && method === "POST") {
    if (role !== "SUPERVISOR") throw new Error("Only SUPERVISOR can sanction engagements (Gate G1)");
    const engId = path.split("/")[2];
    const eng = state.engagements.find((e) => e.id === engId);
    if (!eng) throw new Error("Engagement not found");
    eng.state = "APPROVED";
    eng.approval_ref = body.approval_ref;
    const conv = {
      id: `conv-${Date.now().toString().slice(-4)}`, case_id: eng.case_id, engagement_id: eng.id,
      platform: eng.platform, target: eng.target, state: "ACTIVE", dispatch_lock: false,
      first_message_approved: false, turns_today: 0, pending_draft: eng.approved_first_message || null,
      objective: eng.objective, approval_ref: eng.approval_ref, messages: [], indicators: [], contradictions: [],
    };
    state.conversations.unshift(conv);
    addAudit(userId, role, "ENGAGEMENT_APPROVE", { engagement_id: eng.id, approval_ref: eng.approval_ref });
    return { id: eng.id, state: eng.state, conversation_id: conv.id } as T;
  }

  if (path.endsWith("/revoke") && method === "POST") {
    if (!["SUPERVISOR", "ADMIN"].includes(role)) throw new Error("Only SUPERVISOR or ADMIN can revoke");
    const engId = path.split("/")[2];
    const eng = state.engagements.find((e) => e.id === engId);
    if (eng) eng.state = "REVOKED";
    state.conversations.filter((c) => c.engagement_id === engId).forEach((c) => { c.state = "PAUSED"; c.dispatch_lock = true; });
    addAudit(userId, role, "ENGAGEMENT_REVOKE", { engagement_id: engId, reason: body.reason });
    return { id: engId, state: "REVOKED" } as T;
  }

  if (path === "/conversations") return state.conversations as T;
  if (path.startsWith("/conversations/") && method === "GET") {
    const cid = path.split("/")[2];
    return state.conversations.find((c) => c.id === cid) as T;
  }

  if (path.includes("/conversations/") && method === "POST") {
    const [, , cid, act] = path.split("/");
    const conv = state.conversations.find((c) => c.id === cid);
    if (!conv) throw new Error("Conversation not found");
    if (act === "pause") { conv.state = "PAUSED"; conv.dispatch_lock = true; addAudit(userId, role, "CONVERSATION_PAUSE", { cid }); return { id: cid, state: conv.state } as T; }
    if (act === "resume") { conv.state = "ACTIVE"; conv.dispatch_lock = false; addAudit(userId, role, "CONVERSATION_RESUME", { cid }); return { id: cid, state: conv.state } as T; }
    if (act === "takeover") { conv.state = "TAKEN_OVER"; conv.dispatch_lock = true; addAudit(userId, role, "CONVERSATION_TAKEOVER", { cid }); return { id: cid, state: conv.state } as T; }
    if (act === "stop") { conv.state = "COMPLETED"; conv.dispatch_lock = true; addAudit(userId, role, "CONVERSATION_STOP", { cid }); return { id: cid, state: conv.state } as T; }

    if (act === "approve-first-message" || act === "send-human") {
      if (state.killSwitch) throw new Error("Guard blocked (KILL_SWITCH): kill switch active");
      for (const [rule, pat] of HARD_BLOCKS) {
        if (pat.test(body.text || "")) throw new Error(`Guard blocked (HARD_BLOCK_${rule})`);
      }
      if (act === "approve-first-message") conv.first_message_approved = true;
      const msg = { id: `msg-${Date.now().toString().slice(-4)}`, direction: "OUTBOUND", body: body.text, sent_at: new Date().toISOString(), delivery_status: "DELIVERED_MOCK", is_ai: false, actor_id: userId, sha256: "e4d909c290d0fb1ca068ffaddf22cbd0e4d909c290d0fb1ca068ffaddf22cbd0" };
      conv.messages.push(msg);
      conv.turns_today += 1;
      addAudit(userId, role, "MESSAGE_OUTBOUND", { cid, message_id: msg.id });
      return { allowed: true, message_id: msg.id } as T;
    }

    if (act === "simulate-inbound") {
      const txt = String(body.text || "");
      const msg = { id: `msg-${Date.now().toString().slice(-4)}`, direction: "INBOUND", body: txt, sent_at: new Date().toISOString(), delivery_status: "RECEIVED", is_ai: false, actor_id: "counterparty", sha256: "c0ffee1234567890abcdef1234567890c0ffee1234567890abcdef1234567890" };
      conv.messages.push(msg);
      const upis = txt.match(/\b[a-zA-Z0-9.\-_]{2,64}@(?:okaxis|okhdfcbank|okicici|oksbi|ybl|paytm|upi)\b/gi) || [];
      const phones = txt.match(/(?:\+?91[\s-]?)?[6-9]\d{9}\b/g) || [];
      let extracted = 0;
      upis.forEach((u) => { conv.indicators.push({ id: `ind-${Date.now().toString().slice(-4)}u`, case_id: conv.case_id, conversation_id: conv.id, message_id: msg.id, type: "UPI", raw_value: u, norm_value: u.toLowerCase(), classification: "OBSERVED", status: "ACTIVE" }); extracted++; });
      phones.forEach((p) => { conv.indicators.push({ id: `ind-${Date.now().toString().slice(-4)}p`, case_id: conv.case_id, conversation_id: conv.id, message_id: msg.id, type: "PHONE", raw_value: p, norm_value: `+91${p.replace(/\D/g, "").slice(-10)}`, classification: "OBSERVED", status: "ACTIVE" }); extracted++; });

      const risk = /\b(otp|password|cvv|pin|apk|send money now)\b/i.exec(txt);
      if (risk) {
        conv.state = "PAUSED";
        conv.dispatch_lock = true;
        addAudit("ai-agent", "SYSTEM", "RISK_ESCALATION_PAUSE", { cid, risk: risk[0] });
        return { inbound_message_id: msg.id, indicators_extracted: extracted, correlations_created: 0, risk_flag: true, risk_reason: `Risk signal detected: '${risk[0]}'` } as T;
      }
      if (!state.killSwitch && conv.state === "ACTIVE" && conv.first_message_approved) {
        const reply = { id: `msg-${Date.now().toString().slice(-4)}a`, direction: "OUTBOUND", body: "Thanks for sharing that; could you confirm the registered company name for the invoice?", sent_at: new Date().toISOString(), delivery_status: "DELIVERED_MOCK", is_ai: true, actor_id: "ai-agent", sha256: "f1e2d3c4b5a69788796a5b4c3d2e1f00f1e2d3c4b5a69788796a5b4c3d2e1f00" };
        conv.messages.push(reply);
        conv.turns_today += 1;
      }
      addAudit("system", "SYSTEM", "MESSAGE_INBOUND", { cid, extracted });
      return { inbound_message_id: msg.id, indicators_extracted: extracted, correlations_created: 0, risk_flag: false } as T;
    }
  }

  if (path === "/correlations") return state.correlations as T;
  if (path.endsWith("/decision") && method === "POST") {
    const corId = path.split("/")[2];
    const cor = state.correlations.find((c) => c.id === corId);
    if (cor) { cor.state = body.decision; cor.reviewer_id = userId; cor.note = body.note; }
    addAudit(userId, role, "CORRELATION_DECISION", { corId, decision: body.decision });
    return { id: corId, state: body.decision } as T;
  }

  if (path === "/graph") {
    const nodes: any[] = [];
    const edges: any[] = [];
    state.conversations.forEach((c) => {
      nodes.push({ id: `conv:${c.id}`, type: "CONVERSATION", label: c.id });
      c.indicators.forEach((i: any) => {
        nodes.push({ id: `ind:${i.id}`, type: i.type, label: i.norm_value });
        edges.push({ id: `e-${i.id}`, source: `conv:${c.id}`, target: `ind:${i.id}`, relation: "DISCLOSED_IN" });
      });
    });
    state.correlations.forEach((c) => {
      edges.push({ id: `ec-${c.id}`, source: `ind:${c.indicator_a.id}`, target: `ind:${c.indicator_b.id}`, relation: c.state === "ACCEPTED" ? "REVIEWED_AND_ACCEPTED" : "SAME_IDENTIFIER" });
    });
    return { nodes, edges } as T;
  }

  if (path === "/profiles") {
    return state.conversations.map((c) => ({
      id: `prof-${c.id}`, case_id: c.case_id, account_ref: c.target, platform: c.platform, version: 1,
      verification_status: "PENDING_REVIEW",
      mo_categories: [{ category: c.case_id === "case-001" ? "ecommerce" : "investment_trading" }],
      claims: c.indicators.map((i: any) => ({ id: `clm-${i.id}`, statement: `Disclosed ${i.type}: ${i.norm_value}`, classification: i.classification, evidence_refs: [i.message_id] })),
    })) as T;
  }

  if (path === "/ecommerce/inspect" && method === "POST") {
    const u = String(body.url || "");
    const isB = u.includes("site-b") || u.includes("site_b");
    addAudit(userId, role, "ECOMMERCE_INSPECT", { url: u, status: "INTERACTED" });
    return {
      url: u, status: "INTERACTED",
      detected_interface: isB ? "ENQUIRY_FORM" : "LIVE_CHAT_WIDGET",
      dom_sha256: isB ? "d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3" : "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6",
      extracted_indicators: [
        { type: "UPI", norm_value: "flashdeal.pay@okaxis" },
        { type: "PHONE", norm_value: "+919840123456" },
      ],
      notes: `Adaptively detected ${isB ? "ENQUIRY_FORM" : "LIVE_CHAT_WIDGET"} without site-specific selectors.`,
    } as T;
  }

  if (path === "/evidence/exports") return state.exportsList as T;
  if (path === "/reports" && method === "POST") {
    const exp = { id: `exp-${Date.now().toString().slice(-5)}`, case_id: body.case_id, actor_id: userId, purpose: body.purpose, manifest_sha256: "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08", files: ["raw_messages.json", "indicators.csv", "investigation_records.xlsx", "investigation_report.pdf"] };
    state.exportsList.unshift(exp);
    addAudit(userId, role, "EVIDENCE_EXPORT", { export_id: exp.id });
    return { export_id: exp.id, ...exp } as T;
  }
  if (path === "/evidence/verify" && method === "POST") {
    addAudit(userId, role, "EVIDENCE_VERIFY", { export_id: body.export_id, ok: true });
    return { ok: true, files: [{ filename: "raw_messages.json", ok: true }, { filename: "indicators.csv", ok: true }, { filename: "investigation_records.xlsx", ok: true }, { filename: "investigation_report.pdf", ok: true }] } as T;
  }

  return {} as T;
}
