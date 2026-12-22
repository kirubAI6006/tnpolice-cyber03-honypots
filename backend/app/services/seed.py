"""Seed synthetic local dev data (users, accounts, 1 approved engagement, 2 conversations)."""
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.audit.service import record_audit
from app.db import AppUser, CaseAccess, CaseRef, ConnectedAccount, ConversationRow, EngagementRow
from app.governance.rbac import hash_password
from app.services.dispatch import ingest_inbound_and_process


def seed_dev_data(db: Session) -> None:
    if db.query(AppUser).count() > 0:
        return

    users = [
        AppUser(id="io1", username="io_kavitha", password_hash=hash_password("demo123"), role="IO"),
        AppUser(id="sup1", username="sup_rajan", password_hash=hash_password("demo123"), role="SUPERVISOR"),
        AppUser(id="ana1", username="analyst_meena", password_hash=hash_password("demo123"), role="ANALYST"),
        AppUser(id="adm1", username="admin_karthik", password_hash=hash_password("demo123"), role="ADMIN"),
        AppUser(id="aud1", username="auditor_selvam", password_hash=hash_password("demo123"), role="AUDITOR"),
    ]
    db.add_all(users)

    acc_mock = ConnectedAccount(
        id="acc-mock-1",
        platform="mock",
        label="Synthetic Test Account (MOCK)",
        vault_ref="MOCK_LOCAL_ONLY",
        status="CONNECTED",
        capabilities_json={"can_receive": True, "can_send": True, "is_mock": True},
        status_reason="Local synthetic mock connector",
    )
    acc_tg = ConnectedAccount(
        id="acc-tg-1",
        platform="telegram",
        label="TN Cyber Test Bot",
        vault_ref="P3_TELEGRAM_BOT_TOKEN",
        status="PENDING_APPROVAL",
        capabilities_json={"can_receive": False, "can_send": False, "is_mock": False},
        status_reason="Awaiting bot token provisioning (OD-04)",
    )
    db.add_all([acc_mock, acc_tg])

    case1 = CaseRef(
        id="case-001",
        complaint_ref="NCRP-2026-TN-00412",
        category="ecommerce",
        target_ident="@flashdeal_seller",
        background="Synthetic demo case: fraudulent prepaid electronics offer on messaging + test site.",
        owner_id="io1",
        status="OPEN",
    )
    case2 = CaseRef(
        id="case-002",
        complaint_ref="NCRP-2026-TN-00419",
        category="investment_trading",
        target_ident="@vip_signals_demo",
        background="Synthetic demo case: VIP crypto trading signal group using shared UPI.",
        owner_id="io1",
        status="OPEN",
    )
    db.add_all([case1, case2])
    db.add_all([
        CaseAccess(case_id="case-001", user_id="ana1"),
        CaseAccess(case_id="case-002", user_id="ana1"),
    ])

    now = datetime.now(timezone.utc)
    eng1 = EngagementRow(
        id="eng-001",
        case_id="case-001",
        platform="mock",
        account_id="acc-mock-1",
        target="@flashdeal_seller",
        objective="Clarify seller billing/UPI details and company identity within approved scope",
        allowed_topics=["order inquiry", "invoice", "merchant reference", "delivery"],
        prohibited_topics=["politics", "personal threats"],
        approved_first_message="Hello, I saw the electronics listing; could you share the official billing reference?",
        max_turns_day=20,
        max_duration_hours=72,
        escalation_triggers=["OTP request", "payment pressure", "APK download"],
        supervisor_id="sup1",
        approval_ref="SANCTION-TNCCW-2026-001",
        approved_at=now - timedelta(hours=2),
        starts_at=now - timedelta(hours=2),
        expires_at=now + timedelta(hours=70),
        scope_version=1,
        state="APPROVED",
    )
    eng2 = EngagementRow(
        id="eng-002",
        case_id="case-002",
        platform="mock",
        account_id="acc-mock-1",
        target="@vip_signals_demo",
        objective="Clarify advertised trading platform and disclosed payment handle",
        allowed_topics=["registration link", "billing handle"],
        prohibited_topics=["politics"],
        approved_first_message="Hello, could you share the official registration details for the group?",
        max_turns_day=20,
        max_duration_hours=72,
        supervisor_id="sup1",
        approval_ref="SANCTION-TNCCW-2026-002",
        approved_at=now - timedelta(hours=1),
        starts_at=now - timedelta(hours=1),
        expires_at=now + timedelta(hours=71),
        scope_version=1,
        state="APPROVED",
    )
    db.add_all([eng1, eng2])

    conv1 = ConversationRow(
        id="conv-001",
        case_id="case-001",
        engagement_id="eng-001",
        account_id="acc-mock-1",
        platform="mock",
        external_id="mock-ext-001",
        target="@flashdeal_seller",
        state="ACTIVE",
        first_message_approved=True,
    )
    conv2 = ConversationRow(
        id="conv-002",
        case_id="case-002",
        engagement_id="eng-002",
        account_id="acc-mock-1",
        platform="mock",
        external_id="mock-ext-002",
        target="@vip_signals_demo",
        state="ACTIVE",
        first_message_approved=True,
    )
    db.add_all([conv1, conv2])
    record_audit(db, actor="system", role="SYSTEM", action="DEV_SEED_INIT", target={"cases": 2, "engagements": 2})
    db.commit()

    # Seed realistic synthetic multi-turn messages that demonstrate extraction, contradiction, and EXACT correlation
    ingest_inbound_and_process(
        db,
        conv=conv1,
        body="My name is Ramesh Kumar, based in Chennai. For the order pay to UPI flashdeal.pay@okaxis or call +91 9840123456.",
        platform_msg_id="seed-m1",
    )
    ingest_inbound_and_process(
        db,
        conv=conv1,
        body="Sorry actually my office in Mumbai and my name is Suresh Verma, visit https://flashdeal-demo.example/order",
        platform_msg_id="seed-m2",
    )
    ingest_inbound_and_process(
        db,
        conv=conv2,
        body="Guaranteed return on VIP trading signals! Send registration to UPI flashdeal.pay@okaxis or check https://vip-trade-demo.example",
        platform_msg_id="seed-m3",
    )
