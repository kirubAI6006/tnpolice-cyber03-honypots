#!/usr/bin/env python3
"""Backup & restore utility with SHA-256 verification and audit hash-chain check."""
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.audit.service import verify_db_audit_chain


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def backup_db(db_path: Path, backup_dir: Path) -> dict:
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = backup_dir / f"p3_backup_{stamp}.db"
    shutil.copy2(db_path, dest)
    digest = sha256_file(dest)
    meta = {"backup_file": str(dest), "sha256": digest, "created_at": stamp}
    (backup_dir / f"p3_backup_{stamp}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def restore_and_verify(backup_file: Path, expected_sha256: str, target_db: Path) -> dict:
    actual = sha256_file(backup_file)
    if actual != expected_sha256:
        return {"ok": False, "error": "backup SHA-256 mismatch"}
    shutil.copy2(backup_file, target_db)
    eng = create_engine(f"sqlite:///{target_db}", future=True)
    Sess = sessionmaker(bind=eng, future=True)
    with Sess() as db:
        ok, count, err = verify_db_audit_chain(db)
    return {"ok": ok, "audit_events": count, "error": err, "restored_to": str(target_db)}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: backup_restore.py backup <db_path> <backup_dir> | restore <backup_file> <sha256> <target_db>")
        raise SystemExit(2)
    cmd = sys.argv[1]
    if cmd == "backup":
        print(json.dumps(backup_db(Path(sys.argv[2]), Path(sys.argv[3])), indent=2))
    elif cmd == "restore":
        res = restore_and_verify(Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]))
        print(json.dumps(res, indent=2))
        raise SystemExit(0 if res["ok"] else 1)
