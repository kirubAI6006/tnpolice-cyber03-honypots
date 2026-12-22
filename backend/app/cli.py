"""P3 operational selfcheck CLI (Deployment Guide step 8)."""
import json
import sys
from datetime import datetime, timedelta, timezone
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.audit.service import verify_db_audit_chain
from app.connectors.registry import registry
from app.db import SessionLocal, init_db
from app.governance.guard import Connector, ConvState, Conversation, EngState, Engagement, evaluate


def run_selfcheck() -> dict:
    init_db()
    checks: dict[str, dict] = {}

    # 1. Audit hash chain
    with SessionLocal() as db:
        ok, count, err = verify_db_audit_chain(db)
        checks["audit_chain"] = {"ok": ok, "events": count, "error": err}

        # 2. Audit trigger immutability probe (rollback safe)
        trigger_ok = False
        if count > 0:
            try:
                db.execute(text("DELETE FROM audit_event WHERE id = (SELECT MIN(id) FROM audit_event)"))
                db.flush()
            except IntegrityError:
                db.rollback()
                trigger_ok = True
        else:
            trigger_ok = True
        checks["audit_immutability_trigger"] = {"ok": trigger_ok}

    # 3. Guard hard-block sanity check
    now = datetime.now(timezone.utc)
    eng = Engagement(
        id="sc", case_id="sc", platform="mock", account_id="a", target="@t",
        state=EngState.APPROVED, approval_ref="SC-1",
        starts_at=now - timedelta(minutes=1), expires_at=now + timedelta(hours=1),
    )
    conv = Conversation(id="sc", target="@t", state=ConvState.ACTIVE, first_message_approved=True, has_outbound=True)
    d_block = evaluate(eng, conv, Connector(), "Send me your OTP")
    d_allow = evaluate(eng, conv, Connector(), "Could you share the invoice?")
    checks["guard_sanity"] = {"ok": (not d_block.allowed and d_allow.allowed)}

    # 4. Connectors truthful report
    conns = registry.all_status()
    checks["connectors"] = {"ok": len(conns) >= 5, "statuses": {c["platform"]: c["status"] for c in conns}}

    overall = all(v["ok"] for v in checks.values())
    return {"ok": overall, "checks": checks}


if __name__ == "__main__":
    res = run_selfcheck()
    print(json.dumps(res, indent=2))
    raise SystemExit(0 if res["ok"] else 1)
