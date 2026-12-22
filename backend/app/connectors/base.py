"""Standard connector contract. Platform SDKs/HTTP calls stay strictly inside app/connectors/."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable, Protocol


class ConnectorStatus(str, Enum):
    CONNECTED = "CONNECTED"
    RESTRICTED = "RESTRICTED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    ERROR = "ERROR"
    DISABLED = "DISABLED"


@dataclass
class ConnectorCapabilities:
    can_receive: bool = False
    can_send: bool = False
    can_initiate_first_contact: bool = False
    can_fetch_history: bool = False
    is_mock: bool = False
    notes: str = ""


@dataclass
class IntegrationStatus:
    platform: str
    status: ConnectorStatus
    capabilities: ConnectorCapabilities
    reason: str = ""
    checked_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class InboundMessage:
    platform: str
    external_conversation_id: str
    platform_msg_id: str
    sender_handle: str
    text: str
    sent_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    raw_meta: dict = field(default_factory=dict)


@dataclass
class SendMetadata:
    engagement_id: str
    case_id: str
    guard_decision_id: str
    idempotency_key: str


@dataclass
class DeliveryResult:
    ok: bool
    platform_msg_id: str | None = None
    error: str | None = None
    status: str = "SENT"


@dataclass
class PlatformError:
    code: str
    message: str
    ts: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class PlatformConnector(Protocol):
    name: str

    def connect(self, auth_ref: str) -> IntegrationStatus: ...
    def receive(self) -> Iterable[InboundMessage]: ...
    def send(self, conversation_id: str, text: str, metadata: SendMetadata) -> DeliveryResult: ...
    def fetch_history(self, conversation_id: str, since: datetime | None = None) -> list[InboundMessage]: ...
    def status(self) -> IntegrationStatus: ...
    def capabilities(self) -> ConnectorCapabilities: ...
    def errors(self) -> list[PlatformError]: ...
