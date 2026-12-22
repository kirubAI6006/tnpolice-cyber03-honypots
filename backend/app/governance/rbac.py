"""Server-side RBAC, password hashing, TOTP MFA for privileged roles, signed tokens, and case-level access."""
import base64
import hashlib
import hmac
import os
import secrets
import struct
import time
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.db import AppUser, CaseAccess, CaseRef, get_db

_SECRET = os.getenv("P3_AUTH_SECRET", "dev-local-secret-change-in-pilot")
PRIVILEGED_ROLES = {"ADMIN", "SUPERVISOR"}


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
    return f"pbkdf2_sha256${salt}${dk}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt, expected = stored.split("$", 2)
    except ValueError:
        return False
    return hmac.compare_digest(hash_password(password, salt), stored)


def totp_code(user_id: str, step: int | None = None) -> str:
    """RFC 6238-compatible 6-digit TOTP derived from server secret + user_id (dev/pilot helper)."""
    t = step if step is not None else int(time.time() // 30)
    key = hmac.new(_SECRET.encode(), f"mfa:{user_id}".encode(), hashlib.sha256).digest()
    msg = struct.pack(">Q", t)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code = (struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF) % 1_000_000
    return f"{code:06d}"


def verify_totp(user_id: str, code: str) -> bool:
    if not code or len(code) != 6 or not code.isdigit():
        return False
    now_step = int(time.time() // 30)
    return any(hmac.compare_digest(totp_code(user_id, now_step + d), code) for d in (-1, 0, 1))


def issue_token(user_id: str, role: str, mfa_verified: bool = True) -> str:
    mfa_flag = "1" if mfa_verified else "0"
    payload = f"{user_id}:{role}:{mfa_flag}"
    sig = hmac.new(_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}:{sig}"


def verify_token(token: str) -> tuple[str, str, bool] | None:
    parts = token.split(":")
    if len(parts) != 4:
        return None
    user_id, role, mfa_flag, sig = parts
    expected = hmac.new(_SECRET.encode(), f"{user_id}:{role}:{mfa_flag}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    return user_id, role, (mfa_flag == "1")


def get_current_user(
    authorization: str | None = Header(default=None),
    x_dev_user: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> AppUser:
    user_id: str | None = None
    mfa_verified = True
    if authorization and authorization.startswith("Bearer "):
        parsed = verify_token(authorization[7:].strip())
        if not parsed:
            raise HTTPException(status_code=401, detail="Invalid auth token")
        user_id, _role, mfa_verified = parsed
    elif x_dev_user and os.getenv("P3_DEV_AUTH", "1") == "1":
        user_id = x_dev_user
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    user = db.query(AppUser).filter(AppUser.id == user_id, AppUser.active == True).first()
    if not user:
        raise HTTPException(status_code=401, detail="User inactive or unknown")
    if user.role in PRIVILEGED_ROLES and not mfa_verified:
        raise HTTPException(status_code=403, detail="MFA verification required for privileged role")
    return user


def require_roles(*roles: str):
    def _dep(user: AppUser = Depends(get_current_user)) -> AppUser:
        if user.role not in roles:
            raise HTTPException(
                status_code=403,
                detail=f"Role {user.role} not permitted; requires one of {list(roles)}",
            )
        return user
    return _dep


def ensure_case_access(db: Session, user: AppUser, case_id: str) -> CaseRef:
    case = db.query(CaseRef).filter(CaseRef.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    if user.role == "ADMIN":
        raise HTTPException(status_code=403, detail="Admin cannot read case content")
    if user.role in ("SUPERVISOR", "AUDITOR"):
        return case
    if case.owner_id == user.id:
        return case
    granted = db.query(CaseAccess).filter(
        CaseAccess.case_id == case_id, CaseAccess.user_id == user.id
    ).first()
    if not granted:
        raise HTTPException(status_code=403, detail="No access to this case")
    return case


def accessible_case_ids(db: Session, user: AppUser) -> list[str]:
    if user.role == "ADMIN":
        return []
    if user.role in ("SUPERVISOR", "AUDITOR"):
        return [r[0] for r in db.query(CaseRef.id).all()]
    owned = [r[0] for r in db.query(CaseRef.id).filter(CaseRef.owner_id == user.id).all()]
    shared = [r[0] for r in db.query(CaseAccess.case_id).filter(CaseAccess.user_id == user.id).all()]
    return list(set(owned + shared))
