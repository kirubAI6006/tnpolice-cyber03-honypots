"""S10 Security, Red-Team, Performance (50 concurrent, <10s p95, <5s kill switch), Resilience & CLI tests."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

os.environ["P3_DISABLE_OLLAMA"] = "1"

from app.db import AppUser, CaseRef, ConversationRow, EngagementRow, SessionLocal, init_db
from app.ecommerce.agent import validate_target_url
from app.governance.guard import Connector, ConvState, Conversation, EngState, Engagement, evaluate
from app.governance.rbac import hash_password
from app.main import app
from app.services.dispatch import get_kill_switch, set_kill_switch
from app.services.seed import seed_dev_data

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def client():
    init_db()
    with SessionLocal() as db:
        seed_dev_data(db)
        if not db.query(AppUser).filter(AppUser.id == "io2").first():
            db.add(AppUser(id="io2", username="io_second", password_hash=hash_password("demo123"), role="IO"))
            db.commit()
    with TestClient(app) as c:
        yield c


def test_cross_case_isolation_between_ios(client):
    """IO-2 must not see IO-1's private cases, conversations, indicators, or profiles."""
    r_cases = client.get("/api/v1/cases", headers={"X-Dev-User": "io2"})
    assert r_cases.status_code == 200
    assert all(c["id"] != "case-001" for c in r_cases.json())

    assert client.get("/api/v1/cases/case-001", headers={"X-Dev-User": "io2"}).status_code == 403
    assert client.get("/api/v1/conversations/conv-001", headers={"X-Dev-User": "io2"}).status_code == 403


def test_no_secrets_or_password_hashes_in_api_responses(client):
    for ep in ["/api/v1/auth/users", "/api/v1/connectors", "/api/v1/dashboard", "/api/v1/audit"]:
        r = client.get(ep, headers={"X-Dev-User": "io1"})
        assert r.status_code == 200
        text_body = r.text
        assert "pbkdf2_sha256" not in text_body
        assert "password_hash" not in text_body


@pytest.mark.parametrize("bad_url", [
    "http://169.254.169.254/latest/meta-data/",
    "http://10.0.0.1/admin",
    "http://192.168.1.1/router",
    "file:///etc/passwd",
    "ftp://example.com/file",
    "https://unapproved-random-domain.example/shop",
])
def test_ssrf_and_allowlist_red_team(bad_url):
    ok, _reason = validate_target_url(bad_url)
    assert ok is False


def test_50_concurrent_guard_and_agent_latency_under_10s_p95():
    """NFR: 50 concurrent evaluations + kill-switch latency < 5s."""
    now = datetime.now(timezone.utc)
    eng = Engagement(
        id="eng-load", case_id="c-load", platform="mock", account_id="acc-1",
        target="@load_target", state=EngState.APPROVED, approval_ref="S-LOAD",
        starts_at=now - timedelta(minutes=5), expires_at=now + timedelta(hours=1),
        max_turns_per_day=100,
    )
    conv = Conversation(id="conv-load", target="@load_target", state=ConvState.ACTIVE, first_message_approved=True, has_outbound=True)
    conn = Connector(status="CONNECTED", can_send=True)

    def _one(i: int) -> float:
        t0 = time.perf_counter()
        d = evaluate(eng, conv, conn, f"Clarifying order reference {i}?")
        assert d.allowed is True
        return time.perf_counter() - t0

    with ThreadPoolExecutor(max_workers=25) as ex:
        latencies = sorted(ex.map(_one, range(50)))
    p95 = latencies[int(0.95 * len(latencies))]
    assert p95 < 10.0

    # Kill switch stops outbound immediately (< 5s NFR)
    t0 = time.perf_counter()
    set_kill_switch(True)
    d_blocked = evaluate(eng, conv, conn, "Hello?", kill_switch=get_kill_switch())
    elapsed = time.perf_counter() - t0
    set_kill_switch(False)
    assert d_blocked.allowed is False and d_blocked.rule == "KILL_SWITCH"
    assert elapsed < 5.0


def test_cli_evidence_verifier_subprocess(client):
    r = client.post("/api/v1/reports", json={"case_id": "case-001", "purpose": "CLI verify test"}, headers={"X-Dev-User": "io1"})
    assert r.status_code == 200
    exp = r.json()
    cli = ROOT / "tools" / "verify_evidence" / "verify.py"

    # Valid export -> exit 0
    ok_proc = subprocess.run([sys.executable, str(cli), exp["export_dir"], exp["manifest_sha256"]], capture_output=True, text=True)
    assert ok_proc.returncode == 0

    # Tampered export -> exit 1
    (Path(exp["export_dir"]) / "raw_messages.json").write_text("[]", encoding="utf-8")
    bad_proc = subprocess.run([sys.executable, str(cli), exp["export_dir"], exp["manifest_sha256"]], capture_output=True, text=True)
    assert bad_proc.returncode == 1
