"""Connector contract tests (Mock, Telegram, WhatsApp, Stubs) and verified webhook tests."""
import hashlib
import hmac
import json
import os
from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient

from app.connectors.base import ConnectorStatus, SendMetadata
from app.connectors.mock_connector import MockConnector
from app.connectors.platforms import RestrictedStubConnector, TelegramConnector, WhatsAppConnector
from app.main import app


def _meta():
    return SendMetadata(
        engagement_id="eng-test",
        case_id="case-test",
        guard_decision_id="gd-1",
        idempotency_key="idem-1",
    )


def test_mock_connector_contract():
    c = MockConnector()
    st = c.status()
    assert st.status == ConnectorStatus.CONNECTED
    assert st.capabilities.is_mock is True
    c.push_simulated_inbound("conv-x", "@tester", "Hello test")
    msgs = c.receive()
    assert len(msgs) == 1 and msgs[0].text == "Hello test"
    assert c.receive() == []
    res = c.send("conv-x", "Reply", _meta())
    assert res.ok is True and res.platform_msg_id is not None


def test_telegram_connector_contract_with_mocked_transport(monkeypatch):
    monkeypatch.delenv("P3_TELEGRAM_BOT_TOKEN", raising=False)
    tg = TelegramConnector("P3_TELEGRAM_BOT_TOKEN")
    assert tg.status().status == ConnectorStatus.PENDING_APPROVAL
    assert tg.send("123", "hi", _meta()).ok is False

    monkeypatch.setenv("P3_TELEGRAM_BOT_TOKEN", "fake-test-token")
    get_resp = MagicMock(status_code=200)
    get_resp.json.return_value = {"ok": True, "result": {"username": "tn_test_bot"}}
    post_resp = MagicMock(status_code=200)
    post_resp.json.return_value = {"ok": True, "result": {"message_id": 42}}

    with patch("app.connectors.platforms.httpx.get", return_value=get_resp), \
         patch("app.connectors.platforms.httpx.post", return_value=post_resp):
        st = tg.connect("P3_TELEGRAM_BOT_TOKEN")
        assert st.status == ConnectorStatus.CONNECTED
        assert "@tn_test_bot" in st.reason
        res = tg.send("999", "Clarifying question?", _meta())
        assert res.ok is True and res.platform_msg_id == "42"


def test_whatsapp_connector_contract_with_mocked_transport(monkeypatch):
    monkeypatch.delenv("P3_WHATSAPP_TOKEN", raising=False)
    monkeypatch.delenv("P3_WHATSAPP_PHONE_ID", raising=False)
    wa = WhatsAppConnector()
    assert wa.status().status == ConnectorStatus.PENDING_APPROVAL
    assert wa.send("919840123456", "hi", _meta()).ok is False

    monkeypatch.setenv("P3_WHATSAPP_TOKEN", "fake-wa-token")
    monkeypatch.setenv("P3_WHATSAPP_PHONE_ID", "100200300")
    get_resp = MagicMock(status_code=200)
    post_resp = MagicMock(status_code=200)
    post_resp.json.return_value = {"messages": [{"id": "wamid.abc123"}]}

    with patch("app.connectors.platforms.httpx.get", return_value=get_resp), \
         patch("app.connectors.platforms.httpx.post", return_value=post_resp):
        st = wa.connect("P3_WHATSAPP_TOKEN")
        assert st.status == ConnectorStatus.CONNECTED
        res = wa.send("919840123456", "Clarifying question?", _meta())
        assert res.ok is True and res.platform_msg_id == "wamid.abc123"


def test_restricted_stubs_contract():
    for name, st_val in [("messenger", ConnectorStatus.PENDING_APPROVAL), ("x", ConnectorStatus.RESTRICTED)]:
        stub = RestrictedStubConnector(name, st_val, "Awaiting permission")
        assert stub.status().status == st_val
        assert stub.capabilities().can_send is False
        assert stub.send("c1", "hi", _meta()).ok is False


def test_webhooks_signature_and_idempotency(monkeypatch):
    monkeypatch.setenv("P3_TELEGRAM_WEBHOOK_SECRET", "tg-sec-123")
    monkeypatch.setenv("P3_WHATSAPP_APP_SECRET", "wa-sec-456")

    with TestClient(app) as client:
        # Telegram: bad secret -> 401
        r_bad = client.post("/api/v1/webhooks/telegram", json={"update_id": 77701}, headers={"X-Telegram-Bot-Api-Secret-Token": "wrong"})
        assert r_bad.status_code == 401
        # Telegram: valid secret -> accepted once, second is duplicate
        r1 = client.post("/api/v1/webhooks/telegram", json={"update_id": 77701}, headers={"X-Telegram-Bot-Api-Secret-Token": "tg-sec-123"})
        assert r1.status_code == 200 and r1.json()["duplicate"] is False
        r2 = client.post("/api/v1/webhooks/telegram", json={"update_id": 77701}, headers={"X-Telegram-Bot-Api-Secret-Token": "tg-sec-123"})
        assert r2.status_code == 200 and r2.json()["duplicate"] is True

        # WhatsApp: HMAC-SHA256 verification + dedup
        body = json.dumps({"entry": [{"id": "wa-evt-9901"}]}).encode()
        sig = "sha256=" + hmac.new(b"wa-sec-456", body, hashlib.sha256).hexdigest()
        assert client.post("/api/v1/webhooks/whatsapp", content=body, headers={"X-Hub-Signature-256": "sha256=bad"}).status_code == 401
        w1 = client.post("/api/v1/webhooks/whatsapp", content=body, headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})
        assert w1.status_code == 200 and w1.json()["duplicate"] is False
        w2 = client.post("/api/v1/webhooks/whatsapp", content=body, headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})
        assert w2.status_code == 200 and w2.json()["duplicate"] is True
