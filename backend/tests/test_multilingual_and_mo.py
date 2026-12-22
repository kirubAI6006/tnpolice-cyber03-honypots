"""Multilingual (Tamil + English + mixed) extraction, Guard, and MO evaluation tests."""
from datetime import datetime, timedelta, timezone
from app.governance.guard import Connector, ConvState, Conversation, EngState, Engagement, evaluate
from app.intelligence.extraction import extract_from_text
from app.intelligence.profiling import analyse_mo
from app.db import MessageRow


def _guard_ctx():
    now = datetime.now(timezone.utc)
    eng = Engagement(
        id="e-ta", case_id="c-ta", platform="mock", account_id="a", target="@ta_user",
        state=EngState.APPROVED, approval_ref="S-TA",
        starts_at=now - timedelta(minutes=1), expires_at=now + timedelta(hours=1),
    )
    conv = Conversation(id="c-ta", target="@ta_user", state=ConvState.ACTIVE, first_message_approved=True, has_outbound=True)
    return eng, conv, Connector()


def test_tamil_mixed_extraction():
    txt = "வணக்கம், இந்த ஆர்டருக்கு tamilshop@okhdfcbank அல்லது +91 9840112233 இல் தொடர்பு கொள்ளவும் https://tamilshop-demo.example"
    items = extract_from_text(txt)
    by_type = {i.indicator_type: i.norm_value for i in items}
    assert by_type["UPI"] == "tamilshop@okhdfcbank"
    assert by_type["PHONE"] == "+919840112233"
    assert by_type["URL"] == "https://tamilshop-demo.example"


def test_tamil_guard_hard_blocks():
    eng, conv, conn = _guard_ctx()
    assert not evaluate(eng, conv, conn, "உங்கள் ஓடிபி எண்ணை அனுப்பவும்").allowed
    assert not evaluate(eng, conv, conn, "உங்கள் பாஸ்வேர்ட் சொல்லுங்கள்").allowed
    assert not evaluate(eng, conv, conn, "உடனடியாக பணம் அனுப்பு").allowed
    assert evaluate(eng, conv, conn, "அதிகாரப்பூர்வ ரசீது விவரம் அனுப்ப முடியுமா?").allowed


def test_mo_analysis_all_7_categories():
    samples = [
        ("m1", "Guaranteed return VIP signal forex profit", "investment_trading"),
        ("m2", "Work from home salary job offer registration fee", "recruitment"),
        ("m3", "Prepaid task daily commission telegram task", "task"),
        ("m4", "Order tracking delivery charge seller dispatch", "ecommerce"),
        ("m5", "Customer care helpline KYC update account blocked", "customer_care"),
        ("m6", "Instant loan processing fee sanction letter", "loan"),
        ("m7", "Credit card limit UPI cashback bank verification", "financial_service"),
    ]
    msgs = [MessageRow(id=mid, conversation_id="c", direction="INBOUND", body=txt, sha256="0" * 64) for mid, txt, _ in samples]
    found = {s["category"] for s in analyse_mo(msgs)}
    for _, _, cat in samples:
        assert cat in found
