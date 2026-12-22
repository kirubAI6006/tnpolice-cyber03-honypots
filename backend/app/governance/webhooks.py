"""Webhook signature verification and idempotent deduplication helpers."""
import hashlib
import hmac
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db import WebhookEventRow


def verify_hmac_sha256(secret: str, body: bytes, signature_header: str | None, prefix: str = "sha256=") -> bool:
    if not secret or not signature_header:
        return False
    sig = signature_header[len(prefix):] if prefix and signature_header.startswith(prefix) else signature_header
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig)


def verify_telegram_secret(expected_secret: str, header_value: str | None) -> bool:
    if not expected_secret or not header_value:
        return False
    return hmac.compare_digest(expected_secret, header_value)


def register_webhook_event(db: Session, platform: str, event_key: str) -> bool:
    """Returns True if event is new, False if duplicate."""
    row = WebhookEventRow(platform=platform, event_key=event_key)
    db.add(row)
    try:
        db.flush()
        return True
    except IntegrityError:
        db.rollback()
        return False
