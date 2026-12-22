"""Event bus abstraction: uses Redis Pub/Sub when REDIS_URL is set, in-memory fallback for local dev."""
import json
import os
from typing import Callable


class EventBus:
    def __init__(self, redis_url: str | None = None) -> None:
        self.redis_url = redis_url or os.getenv("REDIS_URL", "")
        self._client = None
        self._local_events: list[dict] = []
        self._subscribers: list[Callable[[dict], None]] = []
        if self.redis_url:
            try:
                import redis
                self._client = redis.from_url(self.redis_url, socket_connect_timeout=1)
                self._client.ping()
            except Exception:
                self._client = None

    @property
    def backend(self) -> str:
        return "redis" if self._client else "in-memory"

    def subscribe(self, fn: Callable[[dict], None]) -> None:
        self._subscribers.append(fn)

    def publish(self, channel: str, payload: dict) -> None:
        event = {"channel": channel, "payload": payload}
        if self._client:
            try:
                self._client.publish(channel, json.dumps(payload))
                return
            except Exception:
                pass
        self._local_events.append(event)
        for fn in self._subscribers:
            fn(event)

    def recent(self, limit: int = 20) -> list[dict]:
        return self._local_events[-limit:]


event_bus = EventBus()
