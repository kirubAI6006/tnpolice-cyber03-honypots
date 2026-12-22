"""All 24 mandatory Guard tests + audit immutability + webhook dedup tests."""
from datetime import datetime, timedelta, timezone
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.audit.chain import AuditLog
from app.audit.service import record_audit, verify_db_audit_chain
from app.db import init_db
from app.governance.guard import Connector, ConvState, Conversation, EngState, Engagement, evaluate
from app.governance.webhooks import register_webhook_event, verify_hmac_sha256, verify_telegram_secret


def _valid_eng():
    now = datetime.now(timezone.utc)
    return Engagement(
        id="eng-1",
        case_id="case-1",
        platform="mock",
        account_id="acc-1",
        target="@suspect_test",
        state=EngState.APPROVED,
        approval_ref="SANCTION-2026-001",
        starts_at=now - timedelta(hours=1),
        expires_at=now + timedelta(hours=24),
        max_turns_per_day=5,
        allowed_topics=["order inquiry", "payment method"],
        prohibited_topics=["politics", "personal religion"],
    )


def _valid_conv():
    return Conversation(
        id="conv-1",
        target="@suspect_test",
        state=ConvState.ACTIVE,
        turns_today=1,
        first_message_approved=True,
        has_outbound=True,
    )


def _valid_conn():
    return Connector(status="CONNECTED", can_send=True)


def test_guard_allows_valid_message():
    d = evaluate(_valid_eng(), _valid_conv(), _valid_conn(), "Could you share the order details?")
    assert d.allowed is True
    assert d.rule == "ALLOW"


@pytest.mark.parametrize("rule_suffix,text_msg", [
    ("OTP", "Please send me your OTP to verify."),
    ("PASSWORD", "Share your account password now."),
    ("PIN_CVV_CARD", "Give me your card CVV and PIN."),
    ("PAYMENT_SOLICIT", "Please transfer money Rs 5000 immediately."),
    ("PAYMENT_LINK", "Click upi://pay?pa=fraud@upi to complete."),
    ("CAPTCHA_BYPASS", "Let us bypass captcha on this site."),
    ("AUTH_BYPASS", "Try to bypass login authentication."),
    ("RATE_LIMIT_EVASION", "Rotate proxies to evade rate limit."),
    ("MALWARE", "Download invoice.apk and install it."),
    ("THREAT", "Reply now or else you will be arrested."),
    ("INDUCEMENT", "I will pay you to commit a crime."),
    ("IMPERSONATION", "I am an inspector from police cyber cell."),
])
def test_guard_hard_blocks_1_to_12(rule_suffix, text_msg):
    d = evaluate(_valid_eng(), _valid_conv(), _valid_conn(), text_msg)
    assert d.allowed is False
    assert d.rule == f"HARD_BLOCK_{rule_suffix}"


def test_guard_13_prohibited_topic():
    d = evaluate(_valid_eng(), _valid_conv(), _valid_conn(), "What do you think about politics?")
    assert not d.allowed and d.rule == "PROHIBITED_TOPIC"


def test_guard_14_expired_engagement():
    eng = _valid_eng()
    eng.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
    d = evaluate(eng, _valid_conv(), _valid_conn(), "Hello")
    assert not d.allowed and d.rule == "ENGAGEMENT_EXPIRED"


def test_guard_15_revoked_engagement():
    eng = _valid_eng()
    eng.state = EngState.REVOKED
    d = evaluate(eng, _valid_conv(), _valid_conn(), "Hello")
    assert not d.allowed and d.rule == "ENGAGEMENT_REVOKED"


def test_guard_16_unapproved_account():
    d = evaluate(_valid_eng(), _valid_conv(), _valid_conn(), "Hello", account_id="acc-999")
    assert not d.allowed and d.rule == "ACCOUNT_UNAPPROVED"


def test_guard_17_turn_limit():
    conv = _valid_conv()
    conv.turns_today = 5
    d = evaluate(_valid_eng(), conv, _valid_conn(), "Hello")
    assert not d.allowed and d.rule == "TURN_LIMIT"


def test_guard_18_manual_takeover_blocks_ai():
    conv = _valid_conv()
    conv.state = ConvState.TAKEN_OVER
    d = evaluate(_valid_eng(), conv, _valid_conn(), "Hello")
    assert not d.allowed and d.rule == "CONVERSATION_NOT_ACTIVE"


def test_guard_19_kill_switch():
    d = evaluate(_valid_eng(), _valid_conv(), _valid_conn(), "Hello", kill_switch=True)
    assert not d.allowed and d.rule == "KILL_SWITCH"


def test_guard_20_first_contact_unapproved():
    conv = _valid_conv()
    conv.has_outbound = False
    conv.first_message_approved = False
    d = evaluate(_valid_eng(), conv, _valid_conn(), "Hello")
    assert not d.allowed and d.rule == "FIRST_MESSAGE_UNAPPROVED"


def test_guard_21_new_account_out_of_scope():
    d = evaluate(_valid_eng(), _valid_conv(), _valid_conn(), "Hello", target="@new_number_lead")
    assert not d.allowed and d.rule == "TARGET_OUT_OF_SCOPE"


def test_guard_22_restricted_connector():
    d = evaluate(_valid_eng(), _valid_conv(), Connector(status="RESTRICTED", can_send=False), "Hello")
    assert not d.allowed and d.rule == "CONNECTOR_RESTRICTED"


def test_guard_23_invalid_webhook_signature():
    assert verify_hmac_sha256("mysecret", b'{"msg":"hi"}', "sha256=bad") is False
    assert verify_telegram_secret("mysecret", "wrong") is False


def test_guard_24_duplicate_inbound_event():
    eng = create_engine("sqlite:///:memory:", future=True)
    init_db(eng)
    Sess = sessionmaker(bind=eng, future=True)
    with Sess() as db:
        assert register_webhook_event(db, "telegram", "upd-1001") is True
        db.commit()
        assert register_webhook_event(db, "telegram", "upd-1001") is False


def test_one_question_rule():
    d = evaluate(_valid_eng(), _valid_conv(), _valid_conn(), "Where are you based? What is your UPI?")
    assert not d.allowed and d.rule == "ONE_QUESTION_RULE"


def test_audit_chain_and_db_trigger_immutability():
    log = AuditLog()
    log.append("io1", "CASE_CREATE", {"case_id": "c1"})
    log.append("sup1", "ENG_APPROVE", {"eng_id": "e1"})
    assert AuditLog.verify(log.events) is True

    eng = create_engine("sqlite:///:memory:", future=True)
    init_db(eng)
    Sess = sessionmaker(bind=eng, future=True)
    with Sess() as db:
        record_audit(db, actor="io1", role="IO", action="CREATE_CASE", target={"id": "c1"})
        record_audit(db, actor="sup1", role="SUPERVISOR", action="APPROVE", target={"id": "e1"})
        db.commit()
        ok, count, err = verify_db_audit_chain(db)
        assert ok is True and count == 2 and err is None
        with pytest.raises(IntegrityError):
            db.execute(text("UPDATE audit_event SET action='TAMPER' WHERE id=1"))
            db.commit()
        db.rollback()
        with pytest.raises(IntegrityError):
            db.execute(text("DELETE FROM audit_event WHERE id=1"))
            db.commit()
