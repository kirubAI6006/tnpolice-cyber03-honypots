"""Official Telegram Bot API and WhatsApp Business Cloud API connectors + honest stubs."""
import os
from datetime import datetime
import httpx
from app.connectors.base import (
    ConnectorCapabilities, ConnectorStatus, DeliveryResult,
    InboundMessage, IntegrationStatus, PlatformError, SendMetadata,
)


def _vault_get(auth_ref: str) -> str | None:
    """Resolve credential by vault reference from environment (never from DB)."""
    return os.getenv(auth_ref)


class TelegramConnector:
    name = "telegram"
    BASE = "https://api.telegram.org"

    def __init__(self, auth_ref: str = "P3_TELEGRAM_BOT_TOKEN") -> None:
        self._auth_ref = auth_ref
        self._errors: list[PlatformError] = []
        self._verified = False
        self._bot_username: str | None = None

    def connect(self, auth_ref: str) -> IntegrationStatus:
        self._auth_ref = auth_ref
        token = _vault_get(auth_ref)
        if not token:
            self._verified = False
            return self.status()
        try:
            r = httpx.get(f"{self.BASE}/bot{token}/getMe", timeout=5.0)
            data = r.json()
            if r.status_code == 200 and data.get("ok"):
                self._verified = True
                self._bot_username = data["result"].get("username")
            else:
                self._verified = False
                self._errors.append(PlatformError("TG_AUTH", str(data.get("description", "getMe failed"))))
        except Exception as exc:
            self._verified = False
            self._errors.append(PlatformError("TG_NET", str(exc)))
        return self.status()

    def receive(self) -> list[InboundMessage]:
        return []  # delivered via verified webhook endpoint

    def send(self, conversation_id: str, text: str, metadata: SendMetadata) -> DeliveryResult:
        token = _vault_get(self._auth_ref)
        if not token or not self._verified:
            return DeliveryResult(ok=False, error="Telegram connector not verified/connected", status="FAILED")
        try:
            r = httpx.post(
                f"{self.BASE}/bot{token}/sendMessage",
                json={"chat_id": conversation_id, "text": text},
                timeout=8.0,
            )
            data = r.json()
            if r.status_code == 200 and data.get("ok"):
                return DeliveryResult(ok=True, platform_msg_id=str(data["result"]["message_id"]), status="SENT")
            err = str(data.get("description", r.text))
            self._errors.append(PlatformError("TG_SEND", err))
            return DeliveryResult(ok=False, error=err, status="FAILED")
        except Exception as exc:
            self._errors.append(PlatformError("TG_SEND_EXC", str(exc)))
            return DeliveryResult(ok=False, error=str(exc), status="FAILED")

    def fetch_history(self, conversation_id: str, since: datetime | None = None) -> list[InboundMessage]:
        return []  # Telegram Bot API does not provide arbitrary chat history fetch

    def capabilities(self) -> ConnectorCapabilities:
        return ConnectorCapabilities(
            can_receive=self._verified,
            can_send=self._verified,
            can_initiate_first_contact=False,  # Bots cannot initiate DM until user starts bot
            can_fetch_history=False,
            is_mock=False,
            notes="Official Telegram Bot API; counterparty must initiate /start first",
        )

    def status(self) -> IntegrationStatus:
        token = _vault_get(self._auth_ref)
        if not token:
            return IntegrationStatus(
                platform=self.name,
                status=ConnectorStatus.PENDING_APPROVAL,
                capabilities=self.capabilities(),
                reason=f"Missing vault secret {self._auth_ref}; credentials not provisioned (OD-04)",
            )
        if not self._verified:
            return IntegrationStatus(
                platform=self.name,
                status=ConnectorStatus.ERROR,
                capabilities=self.capabilities(),
                reason="Token present but getMe health check has not passed",
            )
        return IntegrationStatus(
            platform=self.name,
            status=ConnectorStatus.CONNECTED,
            capabilities=self.capabilities(),
            reason=f"Verified bot @{self._bot_username}",
        )

    def errors(self) -> list[PlatformError]:
        return list(self._errors)


class WhatsAppConnector:
    name = "whatsapp"
    BASE = "https://graph.facebook.com/v20.0"

    def __init__(self, auth_ref: str = "P3_WHATSAPP_TOKEN", phone_id_ref: str = "P3_WHATSAPP_PHONE_ID") -> None:
        self._auth_ref = auth_ref
        self._phone_id_ref = phone_id_ref
        self._verified = False
        self._errors: list[PlatformError] = []

    def connect(self, auth_ref: str) -> IntegrationStatus:
        self._auth_ref = auth_ref
        token = _vault_get(auth_ref)
        phone_id = _vault_get(self._phone_id_ref)
        if not token or not phone_id:
            self._verified = False
            return self.status()
        try:
            r = httpx.get(
                f"{self.BASE}/{phone_id}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5.0,
            )
            if r.status_code == 200:
                self._verified = True
            else:
                self._verified = False
                self._errors.append(PlatformError("WA_AUTH", r.text[:200]))
        except Exception as exc:
            self._verified = False
            self._errors.append(PlatformError("WA_NET", str(exc)))
        return self.status()

    def receive(self) -> list[InboundMessage]:
        return []

    def send(self, conversation_id: str, text: str, metadata: SendMetadata) -> DeliveryResult:
        token = _vault_get(self._auth_ref)
        phone_id = _vault_get(self._phone_id_ref)
        if not token or not phone_id or not self._verified:
            return DeliveryResult(ok=False, error="WhatsApp connector not verified/connected", status="FAILED")
        try:
            r = httpx.post(
                f"{self.BASE}/{phone_id}/messages",
                headers={"Authorization": f"Bearer {token}"},
                json={"messaging_product": "whatsapp", "to": conversation_id, "type": "text", "text": {"body": text}},
                timeout=8.0,
            )
            data = r.json()
            if r.status_code in (200, 201) and data.get("messages"):
                return DeliveryResult(ok=True, platform_msg_id=data["messages"][0]["id"], status="SENT")
            self._errors.append(PlatformError("WA_SEND", str(data)[:200]))
            return DeliveryResult(ok=False, error=str(data)[:200], status="FAILED")
        except Exception as exc:
            self._errors.append(PlatformError("WA_SEND_EXC", str(exc)))
            return DeliveryResult(ok=False, error=str(exc), status="FAILED")

    def fetch_history(self, conversation_id: str, since: datetime | None = None) -> list[InboundMessage]:
        return []

    def capabilities(self) -> ConnectorCapabilities:
        return ConnectorCapabilities(
            can_receive=self._verified,
            can_send=self._verified,
            can_initiate_first_contact=False,  # Requires approved Meta template outside 24h window
            can_fetch_history=False,
            is_mock=False,
            notes="WhatsApp Business Cloud API; replies permitted within 24h customer-service window",
        )

    def status(self) -> IntegrationStatus:
        token = _vault_get(self._auth_ref)
        phone_id = _vault_get(self._phone_id_ref)
        if not token or not phone_id:
            return IntegrationStatus(
                platform=self.name,
                status=ConnectorStatus.PENDING_APPROVAL,
                capabilities=self.capabilities(),
                reason="Missing Meta WhatsApp Cloud API credentials/phone_id (OD-04/OD-05)",
            )
        if not self._verified:
            return IntegrationStatus(
                platform=self.name,
                status=ConnectorStatus.ERROR,
                capabilities=self.capabilities(),
                reason="Credentials present but health probe failed",
            )
        return IntegrationStatus(
            platform=self.name,
            status=ConnectorStatus.CONNECTED,
            capabilities=self.capabilities(),
            reason="Verified WhatsApp Cloud API test number",
        )

    def errors(self) -> list[PlatformError]:
        return list(self._errors)


class RestrictedStubConnector:
    """Honest connector stub for platforms awaiting API permissions/tier approval."""
    def __init__(self, name: str, status_val: ConnectorStatus, reason: str) -> None:
        self.name = name
        self._status = status_val
        self._reason = reason
        self._errors: list[PlatformError] = []

    def connect(self, auth_ref: str) -> IntegrationStatus:
        return self.status()

    def receive(self) -> list[InboundMessage]:
        return []

    def send(self, conversation_id: str, text: str, metadata: SendMetadata) -> DeliveryResult:
        return DeliveryResult(ok=False, error=f"{self.name} connector is {self._status.value}: {self._reason}", status="BLOCKED")

    def fetch_history(self, conversation_id: str, since: datetime | None = None) -> list[InboundMessage]:
        return []

    def capabilities(self) -> ConnectorCapabilities:
        return ConnectorCapabilities(
            can_receive=False,
            can_send=False,
            can_initiate_first_contact=False,
            can_fetch_history=False,
            is_mock=False,
            notes=self._reason,
        )

    def status(self) -> IntegrationStatus:
        return IntegrationStatus(
            platform=self.name,
            status=self._status,
            capabilities=self.capabilities(),
            reason=self._reason,
        )

    def errors(self) -> list[PlatformError]:
        return list(self._errors)
