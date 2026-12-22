"""DB-backed append-only hash-chained audit writer and verifier."""
import hashlib
import json
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.audit.chain import GENESIS, _canon
from app.db import AuditEventRow


def record_audit(
    db: Session,
    *,
    actor: str,
    role: str,
    action: str,
    target: dict | None = None,
    model_version: str | None = None,
) -> AuditEventRow:
    last = db.query(AuditEventRow).order_by(AuditEventRow.id.desc()).first()
    prev = last.hash if last else GENESIS
    ts = datetime.now(timezone.utc).isoformat()
    payload = {
        "actor": actor,
        "role": role,
        "action": action,
        "target": target or {},
        "model_version": model_version,
        "ts": ts,
    }
    h = hashlib.sha256((prev + _canon(payload)).encode()).hexdigest()
    row = AuditEventRow(
        prev_hash=prev,
        hash=h,
        actor=actor,
        role=role,
        action=action,
        target_json=payload["target"],
        model_version=model_version,
        ts=ts,
    )
    db.add(row)
    db.flush()
    return row


def verify_db_audit_chain(db: Session) -> tuple[bool, int, str | None]:
    rows = db.query(AuditEventRow).order_by(AuditEventRow.id.asc()).all()
    prev = GENESIS
    for r in rows:
        if r.prev_hash != prev:
            return False, len(rows), f"prev_hash mismatch at id={r.id}"
        payload = {
            "actor": r.actor,
            "role": r.role,
            "action": r.action,
            "target": r.target_json or {},
            "model_version": r.model_version,
            "ts": r.ts,
        }
        expected = hashlib.sha256((prev + _canon(payload)).encode()).hexdigest()
        if expected != r.hash:
            return False, len(rows), f"hash mismatch at id={r.id}"
        prev = r.hash
    return True, len(rows), None
