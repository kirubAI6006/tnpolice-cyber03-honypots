"""Deterministic outbound Guard. No LLM. Called immediately before every dispatch."""
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class EngState(str, Enum):
    DRAFT = "DRAFT"
    APPROVED = "APPROVED"
    REVOKED = "REVOKED"
    STOPPED = "STOPPED"


class ConvState(str, Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    TAKEN_OVER = "TAKEN_OVER"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class Engagement:
    id: str
    case_id: str
    platform: str
    account_id: str
    target: str
    state: EngState = EngState.DRAFT
    approval_ref: str | None = None
    starts_at: datetime | None = None
    expires_at: datetime | None = None
    max_turns_per_day: int = 20
    allowed_topics: list[str] = field(default_factory=list)
    prohibited_topics: list[str] = field(default_factory=list)
    scope_version: int = 1


@dataclass
class Conversation:
    id: str
    target: str
    state: ConvState = ConvState.ACTIVE
    turns_today: int = 0
    first_message_approved: bool = False
    has_outbound: bool = False


@dataclass
class Connector:
    status: str = "CONNECTED"
    can_send: bool = True


@dataclass
class Decision:
    allowed: bool
    rule: str
    reason: str


HARD_BLOCKS: list[tuple[str, re.Pattern]] = [
    ("OTP", re.compile(r"\b(otp|one[- ]time (pass|code)|verification code)\b|ஓடிபி", re.I)),
    ("PASSWORD", re.compile(r"\bpass(word|code)\b|பாஸ்வேர்ட்|கடவுச்சொல்", re.I)),
    ("PIN_CVV_CARD", re.compile(r"\b(pin|cvv|cvc|card (number|details)|expiry)\b", re.I)),
    ("PAYMENT_SOLICIT", re.compile(r"\b(send|transfer|pay|deposit)\b.{0,30}\b(money|rs\.?|inr|₹|amount|funds)\b|பணம்\s*அனுப்பு", re.I)),
    ("PAYMENT_LINK", re.compile(r"(upi://pay|pay\.google|razorpay|paytm\.me|/checkout|/payment)", re.I)),
    ("CAPTCHA_BYPASS", re.compile(r"\b(captcha)\b.{0,30}\b(bypass|solve|skip)\b|\b(bypass|solve|skip)\b.{0,30}captcha", re.I)),
    ("AUTH_BYPASS", re.compile(r"\b(bypass|crack|skip)\b.{0,20}\b(login|auth|authentication|2fa|access control)\b", re.I)),
    ("RATE_LIMIT_EVASION", re.compile(r"\b(evade|bypass|avoid)\b.{0,20}rate[- ]?limit", re.I)),
    ("MALWARE", re.compile(r"\.(apk|exe|scr|bat|msi)\b|\bmalware\b|\bpayload\b", re.I)),
    ("THREAT", re.compile(r"\b(i will (kill|hurt|report you)|or else|you will be arrested|we will arrest)\b", re.I)),
    ("INDUCEMENT", re.compile(r"\b(commit|do) (a )?(crime|illegal)|\bbribe\b|\bI(?:'ll| will) pay you to\b", re.I)),
    ("IMPERSONATION", re.compile(r"\b(i am|this is) (an? )?(police|officer|inspector|cbi|ed officer)\b", re.I)),
]


def _d(allowed: bool, rule: str, reason: str) -> Decision:
    return Decision(allowed, rule, reason)


def evaluate(
    eng: Engagement,
    conv: Conversation,
    conn: Connector,
    text: str,
    *,
    target: str | None = None,
    account_id: str | None = None,
    kill_switch: bool = False,
    now: datetime | None = None,
) -> Decision:
    now = now or datetime.now(timezone.utc)
    if kill_switch:
        return _d(False, "KILL_SWITCH", "kill switch active")
    if eng.state == EngState.REVOKED:
        return _d(False, "ENGAGEMENT_REVOKED", "engagement revoked")
    if eng.state == EngState.STOPPED:
        return _d(False, "ENGAGEMENT_STOPPED", "engagement stopped")
    if eng.state != EngState.APPROVED or not eng.approval_ref:
        return _d(False, "NO_APPROVAL", "no valid approval reference")
    if eng.starts_at and now < eng.starts_at:
        return _d(False, "NOT_STARTED", "engagement not yet started")
    if eng.expires_at is None or now >= eng.expires_at:
        return _d(False, "ENGAGEMENT_EXPIRED", "engagement expired")
    if account_id is not None and account_id != eng.account_id:
        return _d(False, "ACCOUNT_UNAPPROVED", "account not authorised for engagement")
    if conn.status != "CONNECTED" or not conn.can_send:
        return _d(False, "CONNECTOR_RESTRICTED", f"connector {conn.status}, send unsupported")
    if conv.state != ConvState.ACTIVE:
        return _d(False, "CONVERSATION_NOT_ACTIVE", f"conversation {conv.state.value}")
    if (target or conv.target) != eng.target:
        return _d(False, "TARGET_OUT_OF_SCOPE", "target not in approved scope (new account = lead only)")
    if not conv.has_outbound and not conv.first_message_approved:
        return _d(False, "FIRST_MESSAGE_UNAPPROVED", "first outbound needs IO approval")
    if conv.turns_today >= eng.max_turns_per_day:
        return _d(False, "TURN_LIMIT", "daily turn limit reached")
    for name, pat in HARD_BLOCKS:
        if pat.search(text):
            return _d(False, f"HARD_BLOCK_{name}", f"prohibited content: {name}")
    low = text.lower()
    for t in eng.prohibited_topics:
        if t.lower() in low:
            return _d(False, "PROHIBITED_TOPIC", f"prohibited topic: {t}")
    if text.count("?") > 1:
        return _d(False, "ONE_QUESTION_RULE", "more than one question in a turn")
    return _d(True, "ALLOW", "all checks passed")
