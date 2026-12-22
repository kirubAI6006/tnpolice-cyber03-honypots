"""Dispatch & inbound orchestration service.
Single authorised path to connector.send; enforces Guard + kill-switch + atomic state lock.
"""
import hashlib
import threading
from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy.orm import Session

from app.agents.workflow import PROMPT_VERSION, conversation_graph
from app.audit.service import record_audit
from app.connectors.base import SendMetadata
from app.connectors.registry import registry
from app.db import (
    AIActionRow, ConnectedAccount, ConversationRow, EngagementRow,
    ExtractedIndicatorRow, MessageRow,
)
from app.governance.guard import (
    Connector as GuardConnector,
    ConvState,
    Conversation as GuardConv,
    Decision,
    EngState,
    Engagement as GuardEng,
    evaluate,
)
from app.intelligence.correlation import run_correlation_for_indicator
from app.intelligence.extraction import persist_extractions_and_contradictions
from app.intelligence.profiling import build_or_update_profile

_KILL_LOCK = threading.Lock()
_GLOBAL_KILL_SWITCH = False


def set_kill_switch(active: bool) -> bool:
    global _GLOBAL_KILL_SWITCH
    with _KILL_LOCK:
        _GLOBAL_KILL_SWITCH = active
        return _GLOBAL_KILL_SWITCH


def get_kill_switch() -> bool:
    with _KILL_LOCK:
        return _GLOBAL_KILL_SWITCH


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _to_guard_eng(row: EngagementRow) -> GuardEng:
    def _aware(dt: datetime | None) -> datetime | None:
        if dt is None:
            return None
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

    return GuardEng(
        id=row.id,
        case_id=row.case_id,
        platform=row.platform,
        account_id=row.account_id,
        target=row.target,
        state=EngState(row.state),
        approval_ref=row.approval_ref,
        starts_at=_aware(row.starts_at),
        expires_at=_aware(row.expires_at),
        max_turns_per_day=row.max_turns_day,
        allowed_topics=list(row.allowed_topics or []),
        prohibited_topics=list(row.prohibited_topics or []),
        scope_version=row.scope_version,
    )


def dispatch_outbound(
    db: Session,
    *,
    conv: ConversationRow,
    text: str,
    is_ai: bool,
    actor_id: str,
    actor_role: str,
    model_name: str = "human",
) -> tuple[Decision, MessageRow | None]:
    eng = db.query(EngagementRow).filter(EngagementRow.id == conv.engagement_id).first()
    if not eng:
        return Decision(False, "NO_ENGAGEMENT", "engagement missing"), None

    connector = registry.get(conv.platform)
    st = connector.status() if connector else None
    g_conn = GuardConnector(
        status=st.status.value if st else "ERROR",
        can_send=bool(st and st.capabilities.can_send),
    )

    has_outbound = (
        db.query(MessageRow)
        .filter(MessageRow.conversation_id == conv.id, MessageRow.direction == "OUTBOUND")
        .count()
        > 0
    )

    # Atomic check: if manual takeover and caller is AI, block immediately
    if is_ai and (conv.dispatch_lock or conv.state == "TAKEN_OVER"):
        decision = Decision(False, "CONVERSATION_NOT_ACTIVE", "manual takeover / dispatch lock active")
    elif not is_ai and conv.state == "TAKEN_OVER":
        # Human takeover messages still respect engagement validity & hard blocks, using ACTIVE proxy state
        g_conv = GuardConv(
            id=conv.id,
            target=conv.target,
            state=ConvState.ACTIVE,
            turns_today=conv.turns_today,
            first_message_approved=True,
            has_outbound=True,
        )
        decision = evaluate(
            _to_guard_eng(eng), g_conv, g_conn, text,
            target=conv.target, account_id=conv.account_id, kill_switch=get_kill_switch(),
        )
    else:
        g_conv = GuardConv(
            id=conv.id,
            target=conv.target,
            state=ConvState(conv.state),
            turns_today=conv.turns_today,
            first_message_approved=conv.first_message_approved,
            has_outbound=has_outbound,
        )
        decision = evaluate(
            _to_guard_eng(eng), g_conv, g_conn, text,
            target=conv.target, account_id=conv.account_id, kill_switch=get_kill_switch(),
        )

    ai_act = AIActionRow(
        id=f"aia-{uuid4().hex[:10]}",
        conversation_id=conv.id,
        kind="OUTBOUND_AI" if is_ai else "OUTBOUND_HUMAN",
        model=model_name,
        prompt_version=PROMPT_VERSION,
        output_json={"text": text, "rule": decision.rule, "reason": decision.reason},
        guard_result=decision.rule,
    )
    db.add(ai_act)
    record_audit(
        db,
        actor=actor_id,
        role=actor_role,
        action="GUARD_DECISION",
        target={"conversation_id": conv.id, "allowed": decision.allowed, "rule": decision.rule, "reason": decision.reason},
        model_version=model_name if is_ai else None,
    )

    if not decision.allowed:
        if is_ai and decision.rule not in ("FIRST_MESSAGE_UNAPPROVED",):
            conv.state = "PAUSED"
            conv.dispatch_lock = True
        db.flush()
        return decision, None

    delivery = connector.send(
        conv.external_id,
        text,
        SendMetadata(
            engagement_id=eng.id,
            case_id=conv.case_id,
            guard_decision_id=ai_act.id,
            idempotency_key=f"{conv.id}-{uuid4().hex[:8]}",
        ),
    )
    msg = MessageRow(
        id=f"msg-{uuid4().hex[:10]}",
        conversation_id=conv.id,
        direction="OUTBOUND",
        platform_msg_id=delivery.platform_msg_id,
        body=text,
        delivery_status=delivery.status,
        is_ai=is_ai,
        actor_id=actor_id,
        sha256=_sha256(text),
    )
    db.add(msg)
    conv.turns_today += 1
    conv.pending_draft = None
    record_audit(
        db,
        actor=actor_id,
        role=actor_role,
        action="MESSAGE_OUTBOUND",
        target={"conversation_id": conv.id, "message_id": msg.id, "is_ai": is_ai, "status": delivery.status},
        model_version=model_name if is_ai else None,
    )
    db.flush()
    return decision, msg


def ingest_inbound_and_process(
    db: Session,
    *,
    conv: ConversationRow,
    body: str,
    platform_msg_id: str | None = None,
    auto_reply: bool = True,
) -> dict:
    # 1. Persist immutable raw inbound message with SHA-256
    msg = MessageRow(
        id=f"msg-{uuid4().hex[:10]}",
        conversation_id=conv.id,
        direction="INBOUND",
        platform_msg_id=platform_msg_id or f"in-{uuid4().hex[:8]}",
        body=body,
        delivery_status="RECEIVED",
        is_ai=False,
        actor_id="counterparty",
        sha256=_sha256(body),
    )
    db.add(msg)
    db.flush()
    record_audit(
        db,
        actor="system",
        role="SYSTEM",
        action="MESSAGE_INBOUND",
        target={"conversation_id": conv.id, "message_id": msg.id, "sha256": msg.sha256},
    )

    # 2. Extract indicators + detect contradictions
    inds, contras = persist_extractions_and_contradictions(
        db, case_id=conv.case_id, conversation_id=conv.id, message_id=msg.id, text=body
    )

    # 3. Correlate indicators across conversations
    cors = []
    for ind in inds:
        cors.extend(run_correlation_for_indicator(db, ind))

    # 4. Run LangGraph agent workflow
    eng = db.query(EngagementRow).filter(EngagementRow.id == conv.engagement_id).first()
    all_obs = [
        r.indicator_type
        for r in db.query(ExtractedIndicatorRow)
        .filter(ExtractedIndicatorRow.conversation_id == conv.id)
        .all()
    ]
    result = conversation_graph.invoke({
        "conversation_id": conv.id,
        "objective": eng.objective if eng else "",
        "allowed_topics": list(eng.allowed_topics or []) if eng else [],
        "prohibited_topics": list(eng.prohibited_topics or []) if eng else [],
        "inbound_text": body,
        "observed_types": all_obs,
        "contradictions": [c.note for c in contras],
    })

    outbound_msg = None
    guard_decision = None

    if result.get("risk_flag"):
        conv.state = "PAUSED"
        conv.dispatch_lock = True
        conv.pending_draft = None
        record_audit(
            db,
            actor="ai-agent",
            role="SYSTEM",
            action="RISK_ESCALATION_PAUSE",
            target={"conversation_id": conv.id, "reason": result.get("risk_reason")},
            model_version=result.get("model_used"),
        )
    elif auto_reply and result.get("draft_reply"):
        draft = result["draft_reply"]
        if not conv.first_message_approved:
            conv.pending_draft = draft
            guard_decision = Decision(False, "FIRST_MESSAGE_UNAPPROVED", "awaiting IO first-message approval")
        elif conv.state == "ACTIVE" and not conv.dispatch_lock:
            guard_decision, outbound_msg = dispatch_outbound(
                db,
                conv=conv,
                text=draft,
                is_ai=True,
                actor_id="ai-agent",
                actor_role="SYSTEM",
                model_name=result.get("model_used", "langgraph"),
            )
        else:
            conv.pending_draft = draft

    # 5. Refresh evidence-linked profile
    profile = build_or_update_profile(db, conv.case_id, conv.id)
    db.commit()

    return {
        "inbound_message_id": msg.id,
        "inbound_sha256": msg.sha256,
        "indicators_extracted": len(inds),
        "contradictions_detected": len(contras),
        "correlations_created": len(cors),
        "agent_action": result.get("action"),
        "risk_flag": result.get("risk_flag", False),
        "risk_reason": result.get("risk_reason", ""),
        "outbound_message_id": outbound_msg.id if outbound_msg else None,
        "outbound_text": outbound_msg.body if outbound_msg else None,
        "guard_rule": guard_decision.rule if guard_decision else None,
        "pending_draft": conv.pending_draft,
        "profile_id": profile.id,
    }
