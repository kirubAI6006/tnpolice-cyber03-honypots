"""Honest MOCK connector for local development & synthetic demos. Never labelled LIVE."""
from datetime import datetime
from uuid import uuid4
from app.connectors.base import (
    ConnectorCapabilities, ConnectorStatus, DeliveryResult,
    InboundMessage, IntegrationStatus, PlatformError, SendMetadata,
)


class MockConnector:
    name = "mock"

    def __init__(self) -> None:
        self._connected = True
        self._inbox: list[InboundMessage] = []
        self._sent: list[dict] = []
        self._errors: list[PlatformError] = []

    def connect(self, auth_ref: str) -> IntegrationStatus:
        self._connected = True
        return self.status()

    def push_simulated_inbound(self, conv_id: str, sender: str, text: str, msg_id: str | None = None) -> InboundMessage:
        msg = InboundMessage(
            platform="mock",
            external_conversation_id=conv_id,
            platform_msg_id=msg_id or f"mock-in-{uuid4().hex[:8]}",
            sender_handle=sender,
            text=text,
            raw_meta={"simulated": True, "is_mock": True},
        )
        self._inbox.append(msg)
        return msg

    def receive(self) -> list[InboundMessage]:
        items, self._inbox = self._inbox, []
        return items

    def send(self, conversation_id: str, text: str, metadata: SendMetadata) -> DeliveryResult:
        mid = f"mock-out-{uuid4().hex[:8]}"
        self._sent.append({"conversation_id": conversation_id, "text": text, "msg_id": mid, "meta": metadata})
        return DeliveryResult(ok=True, platform_msg_id=mid, status="DELIVERED_MOCK")

    def fetch_history(self, conversation_id: str, since: datetime | None = None) -> list[InboundMessage]:
        return []

    def capabilities(self) -> ConnectorCapabilities:
        return ConnectorCapabilities(
            can_receive=True,
            can_send=True,
            can_initiate_first_contact=True,
            can_fetch_history=False,
            is_mock=True,
            notes="DEV MOCK ONLY — never represents a live platform integration",
        )

    def status(self) -> IntegrationStatus:
        return IntegrationStatus(
            platform=self.name,
            status=ConnectorStatus.CONNECTED if self._connected else ConnectorStatus.DISABLED,
            capabilities=self.capabilities(),
            reason="Mock connector active for local synthetic dev/demo (NOT a live platform)",
        )

    def errors(self) -> list[PlatformError]:
        return list(self._errors)
