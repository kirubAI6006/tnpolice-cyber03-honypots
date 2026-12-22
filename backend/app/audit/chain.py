"""Append-only hash-chained audit log. hash = SHA-256(prev_hash || canonical JSON)."""
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone

GENESIS = "0" * 64


def _canon(d: dict) -> str:
    return json.dumps(d, sort_keys=True, separators=(",", ":"), default=str)


@dataclass(frozen=True)
class AuditEvent:
    prev_hash: str
    hash: str
    actor: str
    action: str
    target: dict
    ts: str


class AuditLog:
    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    def append(self, actor: str, action: str, target: dict | None = None) -> AuditEvent:
        prev = self._events[-1].hash if self._events else GENESIS
        body = {"actor": actor, "action": action, "target": target or {},
                "ts": datetime.now(timezone.utc).isoformat()}
        h = hashlib.sha256((prev + _canon(body)).encode()).hexdigest()
        ev = AuditEvent(prev, h, actor, action, body["target"], body["ts"])
        self._events.append(ev)
        return ev

    @property
    def events(self) -> tuple[AuditEvent, ...]:
        return tuple(self._events)

    @staticmethod
    def verify(events) -> bool:
        prev = GENESIS
        for e in events:
            body = {"actor": e.actor, "action": e.action, "target": e.target, "ts": e.ts}
            if e.prev_hash != prev:
                return False
            if hashlib.sha256((prev + _canon(body)).encode()).hexdigest() != e.hash:
                return False
            prev = e.hash
        return True
