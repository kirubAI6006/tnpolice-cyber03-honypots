"""Information extraction, type-specific normalisation, classification, and contradiction detection."""
import re
from dataclasses import dataclass
from uuid import uuid4
from sqlalchemy.orm import Session
from app.db import ContradictionRow, ExtractedIndicatorRow


@dataclass
class ExtractedItem:
    indicator_type: str
    raw_value: str
    norm_value: str
    classification: str  # OBSERVED | CLAIMED | INFERRED


_PATTERNS: list[tuple[str, re.Pattern, str]] = [
    ("UPI", re.compile(r"\b([a-zA-Z0-9.\-_]{2,64}@(?:okaxis|okhdfcbank|okicici|oksbi|ybl|ibl|axl|paytm|upi|apl|fbl|icici|sbi|hdfcbank|airtel|jio|kotak|pingpay))\b", re.I), "OBSERVED"),
    ("EMAIL", re.compile(r"\b([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})\b"), "OBSERVED"),
    ("URL", re.compile(r"\b(https?://[^\s<>\"']+)\b", re.I), "OBSERVED"),
    ("WALLET", re.compile(r"\b(0x[a-fA-F0-9]{40}|T[A-Za-z1-9]{33}|bc1[a-z0-9]{25,39}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b"), "OBSERVED"),
    ("BANK", re.compile(r"\b([A-Z]{4}0[A-Z0-9]{6})\b"), "OBSERVED"),  # IFSC
    ("PHONE", re.compile(r"(?:\+?91[\s\-]?)?([6-9]\d{9})\b"), "OBSERVED"),
    ("HANDLE", re.compile(r"(?<!\w)(@[a-zA-Z0-9_]{3,32})\b"), "OBSERVED"),
]

_CLAIM_NAME = re.compile(r"\b(?:my name is|i am|call me|this is)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", re.I)
_CLAIM_LOC = re.compile(r"\b(?:based in|located in|from|office in|branch in)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", re.I)


def normalise(ind_type: str, raw: str) -> str:
    v = raw.strip()
    if ind_type == "PHONE":
        digits = re.sub(r"\D", "", v)
        if len(digits) == 10:
            return f"+91{digits}"
        if len(digits) == 12 and digits.startswith("91"):
            return f"+{digits}"
        return f"+{digits}"
    if ind_type in ("EMAIL", "UPI", "HANDLE"):
        return v.lower()
    if ind_type == "URL":
        return v.split("?")[0].rstrip("/").lower()
    if ind_type == "BANK":
        return v.upper()
    if ind_type == "WALLET":
        return v if not v.startswith("0x") else v.lower()
    return v.lower()


def extract_from_text(text: str) -> list[ExtractedItem]:
    items: list[ExtractedItem] = []
    seen: set[tuple[str, str]] = set()
    upi_norms: set[str] = set()

    for ind_type, pat, cls in _PATTERNS:
        for m in pat.finditer(text):
            raw = m.group(0) if ind_type == "PHONE" else m.group(1)
            norm = normalise(ind_type, raw)
            if ind_type == "UPI":
                upi_norms.add(norm)
            if ind_type == "EMAIL" and norm in upi_norms:
                continue
            if ind_type == "HANDLE" and any(norm[1:] in u for u in upi_norms):
                continue
            key = (ind_type, norm)
            if key not in seen:
                seen.add(key)
                items.append(ExtractedItem(ind_type, raw.strip(), norm, cls))

    for m in _CLAIM_NAME.finditer(text):
        val = m.group(1).strip()
        if val.lower() not in ("police", "officer", "here", "calling", "looking", "asking", "sending"):
            key = ("ALIAS", val.lower())
            if key not in seen:
                seen.add(key)
                items.append(ExtractedItem("ALIAS", val, val.lower(), "CLAIMED"))

    for m in _CLAIM_LOC.finditer(text):
        val = m.group(1).strip()
        key = ("LOCATION", val.lower())
        if key not in seen:
            seen.add(key)
            items.append(ExtractedItem("LOCATION", val, val.lower(), "CLAIMED"))

    return items


def persist_extractions_and_contradictions(
    db: Session,
    *,
    case_id: str,
    conversation_id: str,
    message_id: str,
    text: str,
) -> tuple[list[ExtractedIndicatorRow], list[ContradictionRow]]:
    extracted = extract_from_text(text)
    created_inds: list[ExtractedIndicatorRow] = []
    created_contras: list[ContradictionRow] = []

    prior = (
        db.query(ExtractedIndicatorRow)
        .filter(ExtractedIndicatorRow.conversation_id == conversation_id)
        .all()
    )
    prior_by_type: dict[str, list[ExtractedIndicatorRow]] = {}
    for p in prior:
        prior_by_type.setdefault(p.indicator_type, []).append(p)

    for item in extracted:
        row = ExtractedIndicatorRow(
            id=f"ind-{uuid4().hex[:10]}",
            case_id=case_id,
            conversation_id=conversation_id,
            message_id=message_id,
            indicator_type=item.indicator_type,
            raw_value=item.raw_value,
            norm_value=item.norm_value,
            classification=item.classification,
        )
        db.add(row)
        db.flush()
        created_inds.append(row)

        # Detect neutral contradiction for ALIAS or LOCATION when counterparty changes claim
        if item.indicator_type in ("ALIAS", "LOCATION"):
            for prev in prior_by_type.get(item.indicator_type, []):
                if prev.norm_value != item.norm_value and prev.message_id != message_id:
                    c = ContradictionRow(
                        id=f"con-{uuid4().hex[:10]}",
                        conversation_id=conversation_id,
                        msg_a_id=prev.message_id,
                        msg_b_id=message_id,
                        field_name=item.indicator_type,
                        note=f"Claimed {item.indicator_type} changed from '{prev.raw_value}' to '{item.raw_value}'",
                    )
                    db.add(c)
                    created_contras.append(c)
                    break

    db.flush()
    return created_inds, created_contras
