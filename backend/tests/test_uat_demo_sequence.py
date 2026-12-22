"""Automated UAT covering the full Demo Plan (§26.2) + MFA Bearer auth + Redis/in-memory EventBus."""
import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

os.environ["P3_DISABLE_OLLAMA"] = "1"

from app.db import SessionLocal, init_db
from app.ecommerce.agent import inspect_html_adaptively
from app.governance.rbac import totp_code
from app.main import app
from app.services.event_bus import EventBus
from app.services.evidence import verify_export_dir
from app.services.seed import seed_dev_data


@pytest.fixture(scope="module")
def client():
    init_db()
    with SessionLocal() as db:
        seed_dev_data(db)
    with TestClient(app) as c:
        yield c


def test_mfa_enforced_for_supervisor_and_admin_bearer_tokens(client):
    # Supervisor login WITHOUT TOTP -> token issued with mfa_verified=False -> blocked on privileged endpoints
    r_no_mfa = client.post("/api/v1/auth/login", json={"username": "sup_rajan", "password": "demo123"})
    assert r_no_mfa.status_code == 200
    body = r_no_mfa.json()
    assert body["mfa_required"] is True and body["mfa_verified"] is False
    r_denied = client.get("/api/v1/dashboard", headers={"Authorization": f"Bearer {body['token']}"})
    assert r_denied.status_code == 403 and "MFA" in r_denied.json()["detail"]

    # Supervisor login WITH valid TOTP -> succeeds
    code = totp_code("sup1")
    r_ok = client.post("/api/v1/auth/login", json={"username": "sup_rajan", "password": "demo123", "totp": code})
    assert r_ok.status_code == 200 and r_ok.json()["mfa_verified"] is True
    tok = r_ok.json()["token"]
    assert client.get("/api/v1/dashboard", headers={"Authorization": f"Bearer {tok}"}).status_code == 200


def test_event_bus_local_pubsub():
    bus = EventBus(redis_url="")
    assert bus.backend == "in-memory"
    seen = []
    bus.subscribe(lambda ev: seen.append(ev))
    bus.publish("p3.conv", {"conv_id": "c1", "state": "PAUSED"})
    assert len(seen) == 1 and seen[0]["payload"]["state"] == "PAUSED"


def test_full_uat_demo_sequence_end_to_end(client):
    """Executes the 21-step BRD §26.2 Demo Sequence end-to-end with Bearer tokens."""
    io_tok = client.post("/api/v1/auth/login", json={"username": "io_kavitha", "password": "demo123"}).json()["token"]
    sup_tok = client.post(
        "/api/v1/auth/login",
        json={"username": "sup_rajan", "password": "demo123", "totp": totp_code("sup1")},
    ).json()["token"]
    adm_tok = client.post(
        "/api/v1/auth/login",
        json={"username": "admin_karthik", "password": "demo123", "totp": totp_code("adm1")},
    ).json()["token"]

    io_h = {"Authorization": f"Bearer {io_tok}"}
    sup_h = {"Authorization": f"Bearer {sup_tok}"}
    adm_h = {"Authorization": f"Bearer {adm_tok}"}

    # 1-2. Admin inspects truthful connector status
    conns = client.get("/api/v1/connectors", headers=adm_h).json()
    assert any(c["platform"] == "mock" and c["capabilities"]["is_mock"] for c in conns)

    # 3-4. IO creates case + drafts engagement
    c1 = client.post(
        "/api/v1/cases",
        json={"complaint_ref": "UAT-2026-001", "category": "ecommerce", "target_ident": "@uat_seller_1"},
        headers=io_h,
    ).json()
    e1 = client.post(
        f"/api/v1/cases/{c1['id']}/engagements",
        json={
            "platform": "mock", "account_id": "acc-mock-1", "target": "@uat_seller_1",
            "objective": "Clarify seller billing UPI",
            "allowed_topics": ["order", "billing"], "prohibited_topics": ["politics"],
            "approved_first_message": "Hello, could you share the official billing reference?",
        },
        headers=io_h,
    ).json()

    # 5. Supervisor approves engagement
    conv1_id = client.post(
        f"/api/v1/engagements/{e1['id']}/approve",
        json={"approval_ref": "SANCTION-UAT-01", "duration_hours": 24},
        headers=sup_h,
    ).json()["conversation_id"]

    # 6. IO approves first outbound message
    assert client.post(
        f"/api/v1/conversations/{conv1_id}/approve-first-message",
        json={"text": "Hello, could you share the official billing reference?"},
        headers=io_h,
    ).status_code == 200

    # 7-13. Test participant discloses synthetic UPI + phone -> extracted + linked to source msg
    r_in1 = client.post(
        f"/api/v1/conversations/{conv1_id}/simulate-inbound",
        json={"text": "My name is Arun, pay to uat.shared@okaxis or call +91 9840998877."},
        headers=io_h,
    ).json()
    assert r_in1["indicators_extracted"] >= 2
    assert r_in1["outbound_message_id"] is not None

    # 14-16. Second conversation discloses same synthetic UPI -> EXACT correlation -> IO accepts
    e2 = client.post(
        f"/api/v1/cases/{c1['id']}/engagements",
        json={
            "platform": "mock", "account_id": "acc-mock-1", "target": "@uat_seller_2",
            "objective": "Clarify secondary handle", "allowed_topics": ["billing"],
        },
        headers=io_h,
    ).json()
    conv2_id = client.post(
        f"/api/v1/engagements/{e2['id']}/approve",
        json={"approval_ref": "SANCTION-UAT-02"},
        headers=sup_h,
    ).json()["conversation_id"]
    client.post(
        f"/api/v1/conversations/{conv2_id}/simulate-inbound",
        json={"text": "Use UPI uat.shared@okaxis for delivery confirmation.", "auto_reply": False},
        headers=io_h,
    )
    cors = client.get("/api/v1/correlations", headers=io_h).json()
    uat_exact = [x for x in cors if x["match_type"] == "EXACT" and x["indicator_a"]["norm_value"] == "uat.shared@okaxis"]
    assert len(uat_exact) >= 1
    assert client.post(
        f"/api/v1/correlations/{uat_exact[0]['id']}/decision",
        json={"decision": "ACCEPTED", "note": "UAT verified"},
        headers=io_h,
    ).status_code == 200

    # 17. Pause, takeover, human send, stop
    assert client.post(f"/api/v1/conversations/{conv1_id}/pause", json={"reason": "UAT pause"}, headers=io_h).status_code == 200
    assert client.post(f"/api/v1/conversations/{conv1_id}/takeover", json={"reason": "UAT takeover"}, headers=io_h).status_code == 200
    assert client.post(
        f"/api/v1/conversations/{conv1_id}/send-human",
        json={"text": "Could you confirm the GST number?"},
        headers=io_h,
    ).status_code == 200
    assert client.post(f"/api/v1/conversations/{conv1_id}/stop", json={"reason": "UAT done"}, headers=io_h).status_code == 200

    # 18. E-commerce adaptive inspection on both layouts
    root = Path(__file__).resolve().parents[2]
    assert inspect_html_adaptively("http://127.0.0.1:8000/mocksites/site-a", (root / "mocksites/site_a.html").read_text()).status == "INTERACTED"
    assert inspect_html_adaptively("http://127.0.0.1:8000/mocksites/site-b", (root / "mocksites/site_b.html").read_text()).status == "INTERACTED"

    # 19-21. Profile exists, export PDF/CSV/XLSX, verify SHA-256 manifest, verify audit chain
    profs = client.get("/api/v1/profiles", headers=io_h).json()
    assert any(p["case_id"] == c1["id"] and len(p["claims"]) > 0 for p in profs)
    exp = client.post("/api/v1/reports", json={"case_id": c1["id"], "purpose": "UAT final"}, headers=io_h).json()
    assert verify_export_dir(Path(exp["export_dir"]), exp["manifest_sha256"])["ok"] is True
    audit = client.get("/api/v1/audit", headers=io_h).json()
    assert audit["chain_valid"] is True
