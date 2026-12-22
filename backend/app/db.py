"""Database models and session management.
Production/pilot mandates PostgreSQL 16 (DATABASE_URL). Local dev falls back to SQLite
with matching append-only audit triggers when DATABASE_URL is unset.
"""
import os
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text,
    UniqueConstraint, create_engine, event, text,
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./p3_dev.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class AppUser(Base):
    __tablename__ = "app_user"
    id = Column(String(64), primary_key=True)
    username = Column(String(64), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    role = Column(String(32), nullable=False)  # IO, SUPERVISOR, ANALYST, ADMIN, AUDITOR
    mfa_enabled = Column(Boolean, default=True, nullable=False)
    active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CaseRef(Base):
    __tablename__ = "case_ref"
    id = Column(String(64), primary_key=True)
    complaint_ref = Column(String(128), unique=True, nullable=False)
    category = Column(String(64), nullable=False)
    target_ident = Column(String(256), nullable=False)
    background = Column(Text, default="", nullable=False)
    owner_id = Column(String(64), ForeignKey("app_user.id"), nullable=False)
    status = Column(String(32), default="OPEN", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CaseAccess(Base):
    __tablename__ = "case_access"
    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(String(64), ForeignKey("case_ref.id"), nullable=False)
    user_id = Column(String(64), ForeignKey("app_user.id"), nullable=False)
    __table_args__ = (UniqueConstraint("case_id", "user_id", name="uq_case_user"),)


class ConnectedAccount(Base):
    __tablename__ = "connected_account"
    id = Column(String(64), primary_key=True)
    platform = Column(String(32), nullable=False)
    label = Column(String(128), nullable=False)
    vault_ref = Column(String(128), nullable=False)  # never raw token
    status = Column(String(32), default="PENDING_APPROVAL", nullable=False)
    capabilities_json = Column(JSON, default=dict, nullable=False)
    last_health_at = Column(DateTime(timezone=True), nullable=True)
    status_reason = Column(Text, default="", nullable=False)


class EngagementRow(Base):
    __tablename__ = "engagement"
    id = Column(String(64), primary_key=True)
    case_id = Column(String(64), ForeignKey("case_ref.id"), nullable=False)
    platform = Column(String(32), nullable=False)
    account_id = Column(String(64), ForeignKey("connected_account.id"), nullable=False)
    target = Column(String(256), nullable=False)
    objective = Column(Text, nullable=False)
    allowed_topics = Column(JSON, default=list, nullable=False)
    prohibited_topics = Column(JSON, default=list, nullable=False)
    approved_first_message = Column(Text, default="", nullable=False)
    max_turns_day = Column(Integer, default=20, nullable=False)
    max_duration_hours = Column(Integer, default=72, nullable=False)
    escalation_triggers = Column(JSON, default=list, nullable=False)
    supervisor_id = Column(String(64), ForeignKey("app_user.id"), nullable=True)
    approval_ref = Column(String(128), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    starts_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    scope_version = Column(Integer, default=1, nullable=False)
    state = Column(String(32), default="DRAFT", nullable=False)  # DRAFT/APPROVED/REVOKED/STOPPED/EXPIRED
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ConversationRow(Base):
    __tablename__ = "conversation"
    id = Column(String(64), primary_key=True)
    case_id = Column(String(64), ForeignKey("case_ref.id"), nullable=False)
    engagement_id = Column(String(64), ForeignKey("engagement.id"), nullable=False)
    account_id = Column(String(64), ForeignKey("connected_account.id"), nullable=False)
    platform = Column(String(32), nullable=False)
    external_id = Column(String(128), nullable=False)
    target = Column(String(256), nullable=False)
    state = Column(String(32), default="ACTIVE", nullable=False)  # ACTIVE/PAUSED/TAKEN_OVER/COMPLETED/FAILED
    dispatch_lock = Column(Boolean, default=False, nullable=False)
    first_message_approved = Column(Boolean, default=False, nullable=False)
    turns_today = Column(Integer, default=0, nullable=False)
    pending_draft = Column(Text, nullable=True)
    unresolved_questions = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class MessageRow(Base):
    __tablename__ = "message"
    id = Column(String(64), primary_key=True)
    conversation_id = Column(String(64), ForeignKey("conversation.id"), nullable=False)
    direction = Column(String(16), nullable=False)  # INBOUND / OUTBOUND
    platform_msg_id = Column(String(128), nullable=True)
    body = Column(Text, nullable=False)
    sent_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    delivery_status = Column(String(32), default="RECORDED", nullable=False)
    is_ai = Column(Boolean, default=False, nullable=False)
    actor_id = Column(String(64), nullable=True)
    sha256 = Column(String(64), nullable=False)


class ExtractedIndicatorRow(Base):
    __tablename__ = "extracted_indicator"
    id = Column(String(64), primary_key=True)
    case_id = Column(String(64), ForeignKey("case_ref.id"), nullable=False)
    conversation_id = Column(String(64), ForeignKey("conversation.id"), nullable=False)
    message_id = Column(String(64), ForeignKey("message.id"), nullable=False)
    indicator_type = Column(String(32), nullable=False)  # PHONE/EMAIL/UPI/BANK/WALLET/URL/HANDLE/ALIAS/LOCATION
    raw_value = Column(Text, nullable=False)
    norm_value = Column(Text, nullable=False)
    classification = Column(String(16), nullable=False)  # OBSERVED/CLAIMED/INFERRED
    status = Column(String(32), default="ACTIVE", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class IndicatorReviewRow(Base):
    __tablename__ = "indicator_review"
    id = Column(String(64), primary_key=True)
    indicator_id = Column(String(64), ForeignKey("extracted_indicator.id"), nullable=False)
    user_id = Column(String(64), ForeignKey("app_user.id"), nullable=False)
    action = Column(String(32), nullable=False)
    corrected_value = Column(Text, nullable=True)
    corrected_class = Column(String(16), nullable=True)
    note = Column(Text, default="", nullable=False)
    ts = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ContradictionRow(Base):
    __tablename__ = "contradiction"
    id = Column(String(64), primary_key=True)
    conversation_id = Column(String(64), ForeignKey("conversation.id"), nullable=False)
    msg_a_id = Column(String(64), ForeignKey("message.id"), nullable=False)
    msg_b_id = Column(String(64), ForeignKey("message.id"), nullable=False)
    field_name = Column(String(64), nullable=False)
    note = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CorrelationRow(Base):
    __tablename__ = "correlation"
    id = Column(String(64), primary_key=True)
    ind_a_id = Column(String(64), ForeignKey("extracted_indicator.id"), nullable=False)
    ind_b_id = Column(String(64), ForeignKey("extracted_indicator.id"), nullable=False)
    match_type = Column(String(16), nullable=False)  # EXACT / WEAK / SEMANTIC
    score = Column(Float, nullable=False)
    explanation = Column(Text, nullable=False)
    state = Column(String(16), default="PENDING", nullable=False)  # PENDING / ACCEPTED / REJECTED
    reviewer_id = Column(String(64), ForeignKey("app_user.id"), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    note = Column(Text, default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ProfileRow(Base):
    __tablename__ = "profile"
    id = Column(String(64), primary_key=True)
    case_id = Column(String(64), ForeignKey("case_ref.id"), nullable=False)
    account_ref = Column(String(256), nullable=False)
    platform = Column(String(32), nullable=False)
    version = Column(Integer, default=1, nullable=False)
    verification_status = Column(String(32), default="PENDING_REVIEW", nullable=False)
    mo_categories = Column(JSON, default=list, nullable=False)
    summary_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ProfileClaimRow(Base):
    __tablename__ = "profile_claim"
    id = Column(String(64), primary_key=True)
    profile_id = Column(String(64), ForeignKey("profile.id"), nullable=False)
    statement = Column(Text, nullable=False)
    classification = Column(String(16), nullable=False)
    evidence_refs = Column(JSON, nullable=False)  # non-empty list of message/evidence IDs


class AIActionRow(Base):
    __tablename__ = "ai_action"
    id = Column(String(64), primary_key=True)
    conversation_id = Column(String(64), ForeignKey("conversation.id"), nullable=False)
    kind = Column(String(32), nullable=False)
    model = Column(String(64), nullable=False)
    prompt_version = Column(String(32), nullable=False)
    output_json = Column(JSON, default=dict, nullable=False)
    guard_result = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class InvestigatorActionRow(Base):
    __tablename__ = "investigator_action"
    id = Column(String(64), primary_key=True)
    conversation_id = Column(String(64), ForeignKey("conversation.id"), nullable=True)
    user_id = Column(String(64), ForeignKey("app_user.id"), nullable=False)
    action = Column(String(64), nullable=False)
    reason = Column(Text, default="", nullable=False)
    ts = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class EvidenceObjectRow(Base):
    __tablename__ = "evidence_object"
    id = Column(String(64), primary_key=True)
    case_id = Column(String(64), ForeignKey("case_ref.id"), nullable=False)
    kind = Column(String(32), nullable=False)  # MESSAGE / SCREENSHOT / DOM / ATTACHMENT
    object_ref = Column(String(512), nullable=False)
    sha256 = Column(String(64), nullable=False)
    meta_json = Column(JSON, default=dict, nullable=False)
    captured_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class EvidenceExportRow(Base):
    __tablename__ = "evidence_export"
    id = Column(String(64), primary_key=True)
    case_id = Column(String(64), ForeignKey("case_ref.id"), nullable=False)
    actor_id = Column(String(64), ForeignKey("app_user.id"), nullable=False)
    purpose = Column(String(256), nullable=False)
    export_dir = Column(String(512), nullable=False)
    manifest_sha256 = Column(String(64), nullable=False)
    files_json = Column(JSON, default=list, nullable=False)
    ts = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class WebhookEventRow(Base):
    __tablename__ = "webhook_event"
    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(String(32), nullable=False)
    event_key = Column(String(128), nullable=False)
    received_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (UniqueConstraint("platform", "event_key", name="uq_webhook_event"),)


class AuditEventRow(Base):
    __tablename__ = "audit_event"
    id = Column(Integer, primary_key=True, autoincrement=True)
    prev_hash = Column(String(64), nullable=False)
    hash = Column(String(64), nullable=False)
    actor = Column(String(64), nullable=False)
    role = Column(String(32), nullable=False)
    action = Column(String(64), nullable=False)
    target_json = Column(JSON, default=dict, nullable=False)
    model_version = Column(String(64), nullable=True)
    ts = Column(String(64), nullable=False)


def init_db(target_engine=None) -> None:
    eng = target_engine or engine
    Base.metadata.create_all(bind=eng)
    with eng.begin() as conn:
        if eng.dialect.name == "sqlite":
            conn.execute(text("""
                CREATE TRIGGER IF NOT EXISTS trg_audit_no_update
                BEFORE UPDATE ON audit_event
                BEGIN SELECT RAISE(ABORT, 'audit_event is append-only'); END;
            """))
            conn.execute(text("""
                CREATE TRIGGER IF NOT EXISTS trg_audit_no_delete
                BEFORE DELETE ON audit_event
                BEGIN SELECT RAISE(ABORT, 'audit_event is append-only'); END;
            """))
            conn.execute(text("""
                CREATE TRIGGER IF NOT EXISTS trg_message_no_update
                BEFORE UPDATE OF body, sha256 ON message
                BEGIN SELECT RAISE(ABORT, 'raw message body is immutable'); END;
            """))
            conn.execute(text("""
                CREATE TRIGGER IF NOT EXISTS trg_message_no_delete
                BEFORE DELETE ON message
                BEGIN SELECT RAISE(ABORT, 'raw message is immutable'); END;
            """))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
