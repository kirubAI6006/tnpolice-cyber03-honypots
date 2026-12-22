"""Modus operandi (MO) classification and evidence-linked account profile builder."""
import re
from uuid import uuid4
from sqlalchemy.orm import Session
from app.db import (
    ContradictionRow, ConversationRow, CorrelationRow,
    ExtractedIndicatorRow, MessageRow, ProfileClaimRow, ProfileRow,
)

MO_PATTERNS: dict[str, re.Pattern] = {
    "investment_trading": re.compile(r"\b(guaranteed return|trading|crypto profit|vip signal|doubl(e|ing) money|roi|forex)\b", re.I),
    "recruitment": re.compile(r"\b(job offer|hiring|registration fee|hr interview|work from home salary)\b", re.I),
    "task": re.compile(r"\b(youtube like|review task|prepaid task|daily commission|rate hotel|telegram task)\b", re.I),
    "ecommerce": re.compile(r"\b(order|tracking|delivery charge|seller|product|refund|cod|dispatch)\b", re.I),
    "customer_care": re.compile(r"\b(customer care|helpline|support desk|kyc update|account blocked|refund desk)\b", re.I),
    "loan": re.compile(r"\b(instant loan|processing fee|noc charge|sanction letter|low interest loan)\b", re.I),
    "financial_service": re.compile(r"\b(credit card limit|insurance bonus|upi cashback|bank verification)\b", re.I),
}


def analyse_mo(messages: list[MessageRow]) -> list[dict]:
    suggestions: list[dict] = []
    for cat, pat in MO_PATTERNS.items():
        refs = [m.id for m in messages if m.direction == "INBOUND" and pat.search(m.body)]
        if refs:
            suggestions.append({
                "category": cat,
                "evidence_refs": refs,
                "status": "AI_SUGGESTION_PENDING_VERIFICATION",
            })
    return suggestions


def build_or_update_profile(db: Session, case_id: str, conversation_id: str) -> ProfileRow:
    conv = db.query(ConversationRow).filter(ConversationRow.id == conversation_id).first()
    if not conv:
        raise ValueError("Conversation not found")
    msgs = (
        db.query(MessageRow)
        .filter(MessageRow.conversation_id == conversation_id)
        .order_by(MessageRow.sent_at.asc())
        .all()
    )
    inds = (
        db.query(ExtractedIndicatorRow)
        .filter(ExtractedIndicatorRow.conversation_id == conversation_id)
        .all()
    )
    contras = (
        db.query(ContradictionRow)
        .filter(ContradictionRow.conversation_id == conversation_id)
        .all()
    )
    ind_ids = [i.id for i in inds]
    cors = (
        db.query(CorrelationRow)
        .filter(CorrelationRow.ind_a_id.in_(ind_ids) | CorrelationRow.ind_b_id.in_(ind_ids))
        .all()
        if ind_ids else []
    )
    mo = analyse_mo(msgs)

    prev = (
        db.query(ProfileRow)
        .filter(ProfileRow.case_id == case_id, ProfileRow.account_ref == conv.target)
        .order_by(ProfileRow.version.desc())
        .first()
    )
    version = (prev.version + 1) if prev else 1

    profile = ProfileRow(
        id=f"prof-{uuid4().hex[:10]}",
        case_id=case_id,
        account_ref=conv.target,
        platform=conv.platform,
        version=version,
        verification_status="PENDING_REVIEW",
        mo_categories=mo,
        summary_json={
            "disclaimer": "Investigative intelligence only — not conclusive identity or proof of guilt.",
            "conversation_id": conversation_id,
            "indicator_count": len(inds),
            "contradiction_count": len(contras),
            "correlation_count": len(cors),
            "unresolved_questions": conv.unresolved_questions or [],
        },
    )
    db.add(profile)
    db.flush()

    for ind in inds:
        db.add(ProfileClaimRow(
            id=f"clm-{uuid4().hex[:10]}",
            profile_id=profile.id,
            statement=f"Disclosed {ind.indicator_type}: {ind.raw_value} (normalised: {ind.norm_value})",
            classification=ind.classification,
            evidence_refs=[ind.message_id],
        ))
    for c in contras:
        db.add(ProfileClaimRow(
            id=f"clm-{uuid4().hex[:10]}",
            profile_id=profile.id,
            statement=f"Contradiction noted: {c.note}",
            classification="OBSERVED",
            evidence_refs=[c.msg_a_id, c.msg_b_id],
        ))
    for m in mo:
        db.add(ProfileClaimRow(
            id=f"clm-{uuid4().hex[:10]}",
            profile_id=profile.id,
            statement=f"Possible modus operandi: {m['category']} (AI suggestion pending verification)",
            classification="INFERRED",
            evidence_refs=m["evidence_refs"],
        ))
    db.flush()
    return profile
