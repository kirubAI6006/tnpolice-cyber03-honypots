"""P3 Interactive Honeypots & Suspect Profiling — FastAPI Application."""
import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.audit.service import record_audit, verify_db_audit_chain
from app.connectors.registry import registry
from app.db import (
    AIActionRow, AppUser, AuditEventRow, CaseRef, ConnectedAccount,
    ContradictionRow, ConversationRow, CorrelationRow, EngagementRow,
    EvidenceExportRow, ExtractedIndicatorRow, IndicatorReviewRow,
    InvestigatorActionRow, MessageRow, ProfileClaimRow, ProfileRow,
    SessionLocal, get_db, init_db,
)
from app.ecommerce.agent import run_ecommerce_inspection
from app.governance.rbac import (
    PRIVILEGED_ROLES, accessible_case_ids, ensure_case_access, get_current_user,
    issue_token, require_roles, verify_password, verify_totp,
)
from app.governance.webhooks import register_webhook_event, verify_hmac_sha256, verify_telegram_secret
from app.intelligence.correlation import build_correlation_graph
from app.services.dispatch import (
    dispatch_outbound, get_kill_switch, ingest_inbound_and_process, set_kill_switch,
)
from app.services.evidence import export_case_evidence, verify_export_dir
from app.services.seed import seed_dev_data

ROOT_DIR = Path(__file__).resolve().parents[2]
MOCKSITES_DIR = ROOT_DIR / "mocksites"
EXPORTS_DIR = ROOT_DIR / "exports"
FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"


class WSManager:
    def __init__(self) -> None:
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, event: dict) -> None:
        dead = []
        for ws in self.active:
            try:
                await ws.send_json(event)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)


ws_manager = WSManager()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    if os.getenv("P3_AUTO_SEED", "1") == "1":
        with SessionLocal() as db:
            seed_dev_data(db)
    yield


app = FastAPI(
    title="TN Police P3 — Interactive Honeypots & Suspect Profiling",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Pydantic Schemas ----------

class LoginReq(BaseModel):
    username: str
    password: str
    totp: str | None = None


class CaseCreateReq(BaseModel):
    complaint_ref: str
    category: str
    target_ident: str
    background: str = ""


class EngagementCreateReq(BaseModel):
    platform: str = "mock"
    account_id: str = "acc-mock-1"
    target: str
    objective: str
    allowed_topics: list[str] = Field(default_factory=list)
    prohibited_topics: list[str] = Field(default_factory=list)
    approved_first_message: str = ""
    max_turns_day: int = 20
    max_duration_hours: int = 72
    escalation_triggers: list[str] = Field(default_factory=list)


class ApprovalReq(BaseModel):
    approval_ref: str
    duration_hours: int | None = None


class TextReq(BaseModel):
    text: str


class ReasonReq(BaseModel):
    reason: str = ""


class IndicatorPatchReq(BaseModel):
    corrected_value: str | None = None
    corrected_class: str | None = None
    note: str = ""


class CorrelationDecisionReq(BaseModel):
    decision: str  # ACCEPTED | REJECTED
    note: str = ""


class ReportReq(BaseModel):
    case_id: str
    purpose: str = "Investigation review"


class VerifyReq(BaseModel):
    export_id: str


class EcommerceInspectReq(BaseModel):
    url: str


class SimulateInboundReq(BaseModel):
    text: str
    auto_reply: bool = True


# ---------- Auth & Health ----------

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "kill_switch": get_kill_switch()}


@app.post("/api/v1/auth/login")
def login(req: LoginReq, db: Session = Depends(get_db)):
    user = db.query(AppUser).filter(AppUser.username == req.username, AppUser.active == True).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    mfa_ok = True
    if user.role in PRIVILEGED_ROLES:
        mfa_ok = bool(req.totp and verify_totp(user.id, req.totp))
    record_audit(db, actor=user.id, role=user.role, action="LOGIN", target={"username": user.username, "mfa_verified": mfa_ok})
    db.commit()
    return {
        "token": issue_token(user.id, user.role, mfa_verified=mfa_ok),
        "mfa_verified": mfa_ok,
        "mfa_required": user.role in PRIVILEGED_ROLES and not mfa_ok,
        "user": {"id": user.id, "username": user.username, "role": user.role},
    }


@app.get("/api/v1/auth/users")
def list_demo_users(db: Session = Depends(get_db)):
    """Dev helper listing seeded roles (no password hashes ever returned)."""
    rows = db.query(AppUser).filter(AppUser.active == True).all()
    return [{"id": u.id, "username": u.username, "role": u.role} for u in rows]


# ---------- Dashboard Overview ----------

@app.get("/api/v1/dashboard")
def dashboard_summary(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    cids = accessible_case_ids(db, user)
    cases_count = len(cids)
    pending_eng = db.query(EngagementRow).filter(EngagementRow.state == "DRAFT").count() if user.role != "ADMIN" else 0
    convs = db.query(ConversationRow).filter(ConversationRow.case_id.in_(cids)).all() if cids else []
    active_convs = sum(1 for c in convs if c.state == "ACTIVE")
    paused_convs = sum(1 for c in convs if c.state in ("PAUSED", "TAKEN_OVER"))
    inds = db.query(ExtractedIndicatorRow).filter(ExtractedIndicatorRow.case_id.in_(cids)).all() if cids else []
    ind_ids = [i.id for i in inds]
    pending_cors = (
        db.query(CorrelationRow)
        .filter(CorrelationRow.state == "PENDING", CorrelationRow.ind_a_id.in_(ind_ids))
        .count()
        if ind_ids else 0
    )
    ok_audit, audit_count, audit_err = verify_db_audit_chain(db)
    return {
        "role": user.role,
        "kill_switch": get_kill_switch(),
        "active_cases": cases_count,
        "pending_engagements": pending_eng,
        "active_conversations": active_convs,
        "paused_or_taken_over": paused_convs,
        "indicators_count": len(inds),
        "pending_correlations": pending_cors,
        "audit_valid": ok_audit,
        "audit_events": audit_count,
        "audit_error": audit_err,
        "connectors": registry.all_status(),
    }


# ---------- Cases & Engagements ----------

@app.post("/api/v1/cases")
def create_case(
    req: CaseCreateReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR")),
    db: Session = Depends(get_db),
):
    c = CaseRef(
        id=f"case-{uuid4().hex[:8]}",
        complaint_ref=req.complaint_ref,
        category=req.category,
        target_ident=req.target_ident,
        background=req.background,
        owner_id=user.id,
    )
    db.add(c)
    record_audit(db, actor=user.id, role=user.role, action="CASE_CREATE", target={"case_id": c.id, "ref": c.complaint_ref})
    db.commit()
    return {"id": c.id, "complaint_ref": c.complaint_ref, "category": c.category, "target_ident": c.target_ident, "status": c.status}


@app.get("/api/v1/cases")
def list_cases(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read case content")
    cids = accessible_case_ids(db, user)
    rows = db.query(CaseRef).filter(CaseRef.id.in_(cids)).order_by(CaseRef.created_at.desc()).all() if cids else []
    return [
        {
            "id": r.id, "complaint_ref": r.complaint_ref, "category": r.category,
            "target_ident": r.target_ident, "background": r.background, "status": r.status,
            "owner_id": r.owner_id, "created_at": str(r.created_at),
        }
        for r in rows
    ]


@app.get("/api/v1/cases/{case_id}")
def get_case(case_id: str, user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    c = ensure_case_access(db, user, case_id)
    engs = db.query(EngagementRow).filter(EngagementRow.case_id == case_id).all()
    return {
        "id": c.id, "complaint_ref": c.complaint_ref, "category": c.category,
        "target_ident": c.target_ident, "background": c.background, "status": c.status,
        "engagements": [
            {
                "id": e.id, "platform": e.platform, "target": e.target, "objective": e.objective,
                "state": e.state, "approval_ref": e.approval_ref, "scope_version": e.scope_version,
                "expires_at": str(e.expires_at) if e.expires_at else None,
            }
            for e in engs
        ],
    }


@app.post("/api/v1/cases/{case_id}/engagements")
def create_engagement(
    case_id: str,
    req: EngagementCreateReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR")),
    db: Session = Depends(get_db),
):
    ensure_case_access(db, user, case_id)
    eng = EngagementRow(
        id=f"eng-{uuid4().hex[:8]}",
        case_id=case_id,
        platform=req.platform,
        account_id=req.account_id,
        target=req.target,
        objective=req.objective,
        allowed_topics=req.allowed_topics,
        prohibited_topics=req.prohibited_topics,
        approved_first_message=req.approved_first_message,
        max_turns_day=req.max_turns_day,
        max_duration_hours=req.max_duration_hours,
        escalation_triggers=req.escalation_triggers,
        state="DRAFT",
    )
    db.add(eng)
    record_audit(db, actor=user.id, role=user.role, action="ENGAGEMENT_DRAFT", target={"engagement_id": eng.id, "case_id": case_id})
    db.commit()
    return {"id": eng.id, "state": eng.state, "case_id": case_id, "target": eng.target}


@app.get("/api/v1/engagements")
def list_engagements(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read engagement content")
    cids = accessible_case_ids(db, user)
    rows = db.query(EngagementRow).filter(EngagementRow.case_id.in_(cids)).order_by(EngagementRow.created_at.desc()).all() if cids else []
    return [
        {
            "id": e.id, "case_id": e.case_id, "platform": e.platform, "account_id": e.account_id,
            "target": e.target, "objective": e.objective, "state": e.state,
            "approval_ref": e.approval_ref, "supervisor_id": e.supervisor_id,
            "expires_at": str(e.expires_at) if e.expires_at else None, "scope_version": e.scope_version,
        }
        for e in rows
    ]


@app.post("/api/v1/engagements/{eng_id}/approve")
def approve_engagement(
    eng_id: str,
    req: ApprovalReq,
    user: AppUser = Depends(require_roles("SUPERVISOR")),
    db: Session = Depends(get_db),
):
    eng = db.query(EngagementRow).filter(EngagementRow.id == eng_id).first()
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    if not req.approval_ref.strip():
        raise HTTPException(status_code=400, detail="Written approval_ref required (Gate G1)")
    now = datetime.now(timezone.utc)
    hours = req.duration_hours or eng.max_duration_hours or 72
    eng.state = "APPROVED"
    eng.supervisor_id = user.id
    eng.approval_ref = req.approval_ref.strip()
    eng.approved_at = now
    eng.starts_at = now
    eng.expires_at = now + timedelta(hours=hours)

    # Create conversation slot (first_message_approved=False until IO approves G4)
    conv = ConversationRow(
        id=f"conv-{uuid4().hex[:8]}",
        case_id=eng.case_id,
        engagement_id=eng.id,
        account_id=eng.account_id,
        platform=eng.platform,
        external_id=f"{eng.platform}-{uuid4().hex[:8]}",
        target=eng.target,
        state="ACTIVE",
        first_message_approved=False,
        pending_draft=eng.approved_first_message or None,
    )
    db.add(conv)
    record_audit(db, actor=user.id, role=user.role, action="ENGAGEMENT_APPROVE", target={"engagement_id": eng.id, "approval_ref": eng.approval_ref, "conversation_id": conv.id})
    db.commit()
    return {"id": eng.id, "state": eng.state, "approval_ref": eng.approval_ref, "conversation_id": conv.id}


@app.post("/api/v1/engagements/{eng_id}/revoke")
def revoke_engagement(
    eng_id: str,
    req: ReasonReq,
    user: AppUser = Depends(require_roles("SUPERVISOR", "ADMIN")),
    db: Session = Depends(get_db),
):
    eng = db.query(EngagementRow).filter(EngagementRow.id == eng_id).first()
    if not eng:
        raise HTTPException(status_code=404, detail="Engagement not found")
    eng.state = "REVOKED"
    for c in db.query(ConversationRow).filter(ConversationRow.engagement_id == eng.id).all():
        c.state = "PAUSED"
        c.dispatch_lock = True
    record_audit(db, actor=user.id, role=user.role, action="ENGAGEMENT_REVOKE", target={"engagement_id": eng.id, "reason": req.reason})
    db.commit()
    return {"id": eng.id, "state": eng.state}


# ---------- Connectors & Kill Switch ----------

@app.get("/api/v1/connectors")
def list_connectors(user: AppUser = Depends(get_current_user)):
    return registry.all_status()


@app.post("/api/v1/connectors/{name}/connect")
def connect_platform(
    name: str,
    user: AppUser = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
):
    conn = registry.get(name)
    if not conn:
        raise HTTPException(status_code=404, detail="Unknown connector")
    st = conn.connect(f"P3_{name.upper()}_BOT_TOKEN")
    record_audit(db, actor=user.id, role=user.role, action="CONNECTOR_CONNECT", target={"platform": name, "status": st.status.value})
    db.commit()
    return {"platform": name, "status": st.status.value, "reason": st.reason}


@app.post("/api/v1/kill-switch")
def toggle_kill_switch(
    active: bool,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR", "ADMIN")),
    db: Session = Depends(get_db),
):
    val = set_kill_switch(active)
    record_audit(db, actor=user.id, role=user.role, action="KILL_SWITCH", target={"active": val})
    db.commit()
    return {"kill_switch": val}


# ---------- Conversations ----------

@app.get("/api/v1/conversations")
def list_conversations(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read conversation content")
    cids = accessible_case_ids(db, user)
    rows = db.query(ConversationRow).filter(ConversationRow.case_id.in_(cids)).order_by(ConversationRow.created_at.desc()).all() if cids else []
    return [
        {
            "id": r.id, "case_id": r.case_id, "engagement_id": r.engagement_id,
            "platform": r.platform, "target": r.target, "state": r.state,
            "first_message_approved": r.first_message_approved, "turns_today": r.turns_today,
            "pending_draft": r.pending_draft,
        }
        for r in rows
    ]


@app.get("/api/v1/conversations/{conv_id}")
def get_conversation(conv_id: str, user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    ensure_case_access(db, user, conv.case_id)
    msgs = db.query(MessageRow).filter(MessageRow.conversation_id == conv_id).order_by(MessageRow.sent_at.asc()).all()
    inds = db.query(ExtractedIndicatorRow).filter(ExtractedIndicatorRow.conversation_id == conv_id).all()
    contras = db.query(ContradictionRow).filter(ContradictionRow.conversation_id == conv_id).all()
    eng = db.query(EngagementRow).filter(EngagementRow.id == conv.engagement_id).first()
    return {
        "id": conv.id, "case_id": conv.case_id, "engagement_id": conv.engagement_id,
        "platform": conv.platform, "target": conv.target, "state": conv.state,
        "dispatch_lock": conv.dispatch_lock, "first_message_approved": conv.first_message_approved,
        "turns_today": conv.turns_today, "pending_draft": conv.pending_draft,
        "objective": eng.objective if eng else "",
        "approval_ref": eng.approval_ref if eng else None,
        "messages": [
            {
                "id": m.id, "direction": m.direction, "body": m.body, "sent_at": str(m.sent_at),
                "delivery_status": m.delivery_status, "is_ai": m.is_ai, "actor_id": m.actor_id, "sha256": m.sha256,
            }
            for m in msgs
        ],
        "indicators": [
            {
                "id": i.id, "message_id": i.message_id, "type": i.indicator_type,
                "raw_value": i.raw_value, "norm_value": i.norm_value,
                "classification": i.classification, "status": i.status,
            }
            for i in inds
        ],
        "contradictions": [
            {"id": c.id, "msg_a_id": c.msg_a_id, "msg_b_id": c.msg_b_id, "field": c.field_name, "note": c.note}
            for c in contras
        ],
    }


@app.post("/api/v1/conversations/{conv_id}/approve-first-message")
def approve_first_message(
    conv_id: str,
    req: TextReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR")),
    db: Session = Depends(get_db),
):
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    ensure_case_access(db, user, conv.case_id)
    conv.first_message_approved = True
    decision, msg = dispatch_outbound(
        db, conv=conv, text=req.text, is_ai=False, actor_id=user.id, actor_role=user.role,
    )
    db.add(InvestigatorActionRow(id=f"inv-{uuid4().hex[:8]}", conversation_id=conv.id, user_id=user.id, action="APPROVE_FIRST_MSG", reason=decision.rule))
    db.commit()
    if not decision.allowed:
        raise HTTPException(status_code=400, detail=f"Guard blocked ({decision.rule}): {decision.reason}")
    return {"allowed": True, "message_id": msg.id if msg else None}


@app.post("/api/v1/conversations/{conv_id}/simulate-inbound")
async def simulate_inbound(
    conv_id: str,
    req: SimulateInboundReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR")),
    db: Session = Depends(get_db),
):
    """Synthetic dev endpoint to feed a consenting-participant / test message into a mock conversation."""
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    ensure_case_access(db, user, conv.case_id)
    res = ingest_inbound_and_process(db, conv=conv, body=req.text, auto_reply=req.auto_reply)
    await ws_manager.broadcast({"event": "conversation_update", "conversation_id": conv_id, "summary": res})
    return res


@app.post("/api/v1/conversations/{conv_id}/send-human")
async def send_human_message(
    conv_id: str,
    req: TextReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR")),
    db: Session = Depends(get_db),
):
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    ensure_case_access(db, user, conv.case_id)
    decision, msg = dispatch_outbound(
        db, conv=conv, text=req.text, is_ai=False, actor_id=user.id, actor_role=user.role,
    )
    db.commit()
    if not decision.allowed:
        raise HTTPException(status_code=400, detail=f"Guard blocked ({decision.rule}): {decision.reason}")
    await ws_manager.broadcast({"event": "human_message", "conversation_id": conv_id})
    return {"allowed": True, "message_id": msg.id if msg else None}


@app.post("/api/v1/conversations/{conv_id}/pause")
def pause_conv(conv_id: str, req: ReasonReq, user: AppUser = Depends(require_roles("IO", "SUPERVISOR", "ADMIN")), db: Session = Depends(get_db)):
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if user.role != "ADMIN":
        ensure_case_access(db, user, conv.case_id)
    conv.state = "PAUSED"
    conv.dispatch_lock = True
    db.add(InvestigatorActionRow(id=f"inv-{uuid4().hex[:8]}", conversation_id=conv.id, user_id=user.id, action="PAUSE", reason=req.reason))
    record_audit(db, actor=user.id, role=user.role, action="CONVERSATION_PAUSE", target={"conversation_id": conv.id, "reason": req.reason})
    db.commit()
    return {"id": conv.id, "state": conv.state}


@app.post("/api/v1/conversations/{conv_id}/resume")
def resume_conv(conv_id: str, req: ReasonReq, user: AppUser = Depends(require_roles("IO", "SUPERVISOR")), db: Session = Depends(get_db)):
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    ensure_case_access(db, user, conv.case_id)
    eng = db.query(EngagementRow).filter(EngagementRow.id == conv.engagement_id).first()
    if not eng or eng.state != "APPROVED":
        raise HTTPException(status_code=400, detail="Cannot resume without valid approved engagement")
    conv.state = "ACTIVE"
    conv.dispatch_lock = False
    db.add(InvestigatorActionRow(id=f"inv-{uuid4().hex[:8]}", conversation_id=conv.id, user_id=user.id, action="RESUME", reason=req.reason))
    record_audit(db, actor=user.id, role=user.role, action="CONVERSATION_RESUME", target={"conversation_id": conv.id})
    db.commit()
    return {"id": conv.id, "state": conv.state}


@app.post("/api/v1/conversations/{conv_id}/takeover")
def takeover_conv(conv_id: str, req: ReasonReq, user: AppUser = Depends(require_roles("IO", "SUPERVISOR")), db: Session = Depends(get_db)):
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    ensure_case_access(db, user, conv.case_id)
    conv.state = "TAKEN_OVER"
    conv.dispatch_lock = True
    conv.pending_draft = None
    db.add(InvestigatorActionRow(id=f"inv-{uuid4().hex[:8]}", conversation_id=conv.id, user_id=user.id, action="TAKEOVER", reason=req.reason))
    record_audit(db, actor=user.id, role=user.role, action="CONVERSATION_TAKEOVER", target={"conversation_id": conv.id, "reason": req.reason})
    db.commit()
    return {"id": conv.id, "state": conv.state, "dispatch_lock": True}


@app.post("/api/v1/conversations/{conv_id}/stop")
def stop_conv(conv_id: str, req: ReasonReq, user: AppUser = Depends(require_roles("IO", "SUPERVISOR", "ADMIN")), db: Session = Depends(get_db)):
    conv = db.query(ConversationRow).filter(ConversationRow.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if user.role != "ADMIN":
        ensure_case_access(db, user, conv.case_id)
    conv.state = "COMPLETED"
    conv.dispatch_lock = True
    eng = db.query(EngagementRow).filter(EngagementRow.id == conv.engagement_id).first()
    if eng:
        eng.state = "STOPPED"
    db.add(InvestigatorActionRow(id=f"inv-{uuid4().hex[:8]}", conversation_id=conv.id, user_id=user.id, action="STOP", reason=req.reason))
    record_audit(db, actor=user.id, role=user.role, action="CONVERSATION_STOP", target={"conversation_id": conv.id, "reason": req.reason})
    db.commit()
    return {"id": conv.id, "state": conv.state, "engagement_state": "STOPPED"}


# ---------- Indicators, Correlations, Graph, Profiles ----------

@app.get("/api/v1/indicators")
def list_indicators(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read case indicators")
    cids = accessible_case_ids(db, user)
    rows = db.query(ExtractedIndicatorRow).filter(ExtractedIndicatorRow.case_id.in_(cids)).order_by(ExtractedIndicatorRow.created_at.desc()).all() if cids else []
    return [
        {
            "id": i.id, "case_id": i.case_id, "conversation_id": i.conversation_id,
            "message_id": i.message_id, "type": i.indicator_type, "raw_value": i.raw_value,
            "norm_value": i.norm_value, "classification": i.classification, "status": i.status,
        }
        for i in rows
    ]


@app.patch("/api/v1/indicators/{ind_id}")
def review_indicator(
    ind_id: str,
    req: IndicatorPatchReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR", "ANALYST")),
    db: Session = Depends(get_db),
):
    ind = db.query(ExtractedIndicatorRow).filter(ExtractedIndicatorRow.id == ind_id).first()
    if not ind:
        raise HTTPException(status_code=404, detail="Indicator not found")
    ensure_case_access(db, user, ind.case_id)
    # Never overwrite original extraction event — store review event separately
    rev = IndicatorReviewRow(
        id=f"rev-{uuid4().hex[:8]}",
        indicator_id=ind.id,
        user_id=user.id,
        action="CORRECT",
        corrected_value=req.corrected_value,
        corrected_class=req.corrected_class,
        note=req.note,
    )
    db.add(rev)
    record_audit(db, actor=user.id, role=user.role, action="INDICATOR_REVIEW", target={"indicator_id": ind.id, "review_id": rev.id})
    db.commit()
    return {"review_id": rev.id, "indicator_id": ind.id, "original_preserved": True}


@app.get("/api/v1/correlations")
def list_correlations(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read correlations")
    cids = set(accessible_case_ids(db, user))
    inds = {i.id: i for i in db.query(ExtractedIndicatorRow).filter(ExtractedIndicatorRow.case_id.in_(cids)).all()} if cids else {}
    rows = db.query(CorrelationRow).order_by(CorrelationRow.created_at.desc()).all()
    out = []
    for c in rows:
        if c.ind_a_id in inds and c.ind_b_id in inds:
            ia, ib = inds[c.ind_a_id], inds[c.ind_b_id]
            out.append({
                "id": c.id, "match_type": c.match_type, "score": c.score, "explanation": c.explanation,
                "state": c.state, "reviewer_id": c.reviewer_id, "note": c.note,
                "indicator_a": {"id": ia.id, "type": ia.indicator_type, "norm_value": ia.norm_value, "case_id": ia.case_id, "conversation_id": ia.conversation_id, "message_id": ia.message_id},
                "indicator_b": {"id": ib.id, "type": ib.indicator_type, "norm_value": ib.norm_value, "case_id": ib.case_id, "conversation_id": ib.conversation_id, "message_id": ib.message_id},
            })
    return out


@app.post("/api/v1/correlations/{cor_id}/decision")
def decide_correlation(
    cor_id: str,
    req: CorrelationDecisionReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR", "ANALYST")),
    db: Session = Depends(get_db),
):
    if req.decision not in ("ACCEPTED", "REJECTED"):
        raise HTTPException(status_code=400, detail="Decision must be ACCEPTED or REJECTED")
    cor = db.query(CorrelationRow).filter(CorrelationRow.id == cor_id).first()
    if not cor:
        raise HTTPException(status_code=404, detail="Correlation not found")
    cor.state = req.decision
    cor.reviewer_id = user.id
    cor.reviewed_at = datetime.now(timezone.utc)
    cor.note = req.note
    record_audit(db, actor=user.id, role=user.role, action="CORRELATION_DECISION", target={"correlation_id": cor.id, "decision": req.decision, "note": req.note})
    db.commit()
    return {"id": cor.id, "state": cor.state, "reviewer_id": user.id}


@app.get("/api/v1/graph")
def correlation_graph(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read case graph")
    return build_correlation_graph(db, accessible_case_ids(db, user))


@app.get("/api/v1/profiles")
def list_profiles(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read profiles")
    cids = accessible_case_ids(db, user)
    rows = db.query(ProfileRow).filter(ProfileRow.case_id.in_(cids)).order_by(ProfileRow.created_at.desc()).all() if cids else []
    out = []
    for p in rows:
        claims = db.query(ProfileClaimRow).filter(ProfileClaimRow.profile_id == p.id).all()
        out.append({
            "id": p.id, "case_id": p.case_id, "account_ref": p.account_ref, "platform": p.platform,
            "version": p.version, "verification_status": p.verification_status,
            "mo_categories": p.mo_categories, "summary": p.summary_json,
            "claims": [
                {"id": cl.id, "statement": cl.statement, "classification": cl.classification, "evidence_refs": cl.evidence_refs}
                for cl in claims
            ],
        })
    return out


# ---------- E-Commerce Adaptive Inspection ----------

@app.post("/api/v1/ecommerce/inspect")
def inspect_ecommerce(
    req: EcommerceInspectReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR", "ANALYST")),
    db: Session = Depends(get_db),
):
    res = run_ecommerce_inspection(req.url)
    record_audit(db, actor=user.id, role=user.role, action="ECOMMERCE_INSPECT", target={"url": req.url, "status": res.status, "stop_reason": res.stop_reason, "dom_sha256": res.dom_sha256})
    db.commit()
    return {
        "url": res.url, "status": res.status, "stop_reason": res.stop_reason,
        "detected_interface": res.detected_interface, "dom_sha256": res.dom_sha256,
        "extracted_indicators": res.extracted_indicators, "notes": res.notes,
    }


# ---------- Evidence, Reports, Audit ----------

@app.post("/api/v1/reports")
def generate_report(
    req: ReportReq,
    user: AppUser = Depends(require_roles("IO", "SUPERVISOR")),
    db: Session = Depends(get_db),
):
    ensure_case_access(db, user, req.case_id)
    exp = export_case_evidence(
        db, case_id=req.case_id, actor_id=user.id, actor_role=user.role,
        purpose=req.purpose, output_root=EXPORTS_DIR,
    )
    return {
        "export_id": exp.id, "case_id": exp.case_id, "manifest_sha256": exp.manifest_sha256,
        "export_dir": exp.export_dir, "files": exp.files_json,
    }


@app.get("/api/v1/evidence/exports")
def list_exports(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    cids = accessible_case_ids(db, user)
    rows = db.query(EvidenceExportRow).filter(EvidenceExportRow.case_id.in_(cids)).order_by(EvidenceExportRow.ts.desc()).all() if cids else []
    return [
        {"id": r.id, "case_id": r.case_id, "actor_id": r.actor_id, "purpose": r.purpose, "manifest_sha256": r.manifest_sha256, "files": r.files_json, "ts": str(r.ts)}
        for r in rows
    ]


@app.post("/api/v1/evidence/verify")
def verify_evidence(
    req: VerifyReq,
    user: AppUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exp = db.query(EvidenceExportRow).filter(EvidenceExportRow.id == req.export_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Export not found")
    if user.role != "ADMIN":
        ensure_case_access(db, user, exp.case_id)
    res = verify_export_dir(Path(exp.export_dir), exp.manifest_sha256)
    record_audit(db, actor=user.id, role=user.role, action="EVIDENCE_VERIFY", target={"export_id": exp.id, "ok": res["ok"]})
    db.commit()
    return res


@app.get("/api/v1/audit")
def list_audit(user: AppUser = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(AuditEventRow).order_by(AuditEventRow.id.desc()).limit(200).all()
    ok, count, err = verify_db_audit_chain(db)
    return {
        "chain_valid": ok,
        "total_events": count,
        "error": err,
        "events": [
            {
                "id": r.id, "actor": r.actor, "role": r.role, "action": r.action,
                "target": r.target_json, "model_version": r.model_version,
                "hash": r.hash, "prev_hash": r.prev_hash, "ts": r.ts,
            }
            for r in rows
        ],
    }


# ---------- Verified Webhooks (Telegram & WhatsApp) ----------

@app.post("/api/v1/webhooks/telegram")
async def webhook_telegram(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    secret = os.getenv("P3_TELEGRAM_WEBHOOK_SECRET", "")
    if not verify_telegram_secret(secret, x_telegram_bot_api_secret_token):
        raise HTTPException(status_code=401, detail="Invalid Telegram webhook secret")
    payload = await request.json()
    update_id = str(payload.get("update_id", ""))
    if not update_id or not register_webhook_event(db, "telegram", update_id):
        return {"ok": True, "duplicate": True}
    db.commit()
    return {"ok": True, "duplicate": False, "update_id": update_id}


@app.post("/api/v1/webhooks/whatsapp")
async def webhook_whatsapp(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    raw = await request.body()
    secret = os.getenv("P3_WHATSAPP_APP_SECRET", "")
    if not verify_hmac_sha256(secret, raw, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid WhatsApp webhook signature")
    payload = await request.json()
    event_key = str(payload.get("entry", [{}])[0].get("id", uuid4().hex))
    if not register_webhook_event(db, "whatsapp", event_key):
        return {"ok": True, "duplicate": True}
    db.commit()
    return {"ok": True, "duplicate": False}


# ---------- WebSocket ----------

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws_manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)


# ---------- Authorised Mock E-Commerce Test Sites ----------

@app.get("/mocksites/site-a", response_class=HTMLResponse)
def mock_site_a():
    return FileResponse(MOCKSITES_DIR / "site_a.html")


@app.get("/mocksites/site-b", response_class=HTMLResponse)
def mock_site_b():
    return FileResponse(MOCKSITES_DIR / "site_b.html")


# Serve built frontend if present
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
