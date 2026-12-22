"""Connector registry with truthful health reporting."""
from app.connectors.base import ConnectorStatus, PlatformConnector
from app.connectors.mock_connector import MockConnector
from app.connectors.platforms import RestrictedStubConnector, TelegramConnector, WhatsAppConnector


class ConnectorRegistry:
    def __init__(self) -> None:
        self._connectors: dict[str, PlatformConnector] = {
            "mock": MockConnector(),
            "telegram": TelegramConnector(),
            "whatsapp": WhatsAppConnector(),
            "messenger": RestrictedStubConnector(
                "messenger",
                ConnectorStatus.PENDING_APPROVAL,
                "Meta Graph API pages_messaging permission pending app review (OD-05)",
            ),
            "instagram": RestrictedStubConnector(
                "instagram",
                ConnectorStatus.PENDING_APPROVAL,
                "Instagram Messaging API eligibility & Meta app review pending (OD-05)",
            ),
            "x": RestrictedStubConnector(
                "x",
                ConnectorStatus.RESTRICTED,
                "X API v2 DM endpoints require elevated/Pro tier & approval (OD-12)",
            ),
        }

    def get(self, name: str) -> PlatformConnector | None:
        return self._connectors.get(name.lower())

    def all_status(self) -> list[dict]:
        out = []
        for name, conn in self._connectors.items():
            st = conn.status()
            out.append({
                "platform": name,
                "status": st.status.value,
                "reason": st.reason,
                "checked_at": st.checked_at,
                "capabilities": {
                    "can_receive": st.capabilities.can_receive,
                    "can_send": st.capabilities.can_send,
                    "can_initiate_first_contact": st.capabilities.can_initiate_first_contact,
                    "can_fetch_history": st.capabilities.can_fetch_history,
                    "is_mock": st.capabilities.is_mock,
                    "notes": st.capabilities.notes,
                },
                "error_count": len(conn.errors()),
            })
        return out


registry = ConnectorRegistry()
