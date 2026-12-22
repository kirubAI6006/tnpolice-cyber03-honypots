"""Evidence export (PDF, CSV, XLSX), SHA-256 manifest generation, and tamper verification."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.audit.service import record_audit
from app.db import (
    CaseRef, ConversationRow, CorrelationRow, EvidenceExportRow,
    ExtractedIndicatorRow, MessageRow, ProfileClaimRow, ProfileRow,
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def export_case_evidence(
    db: Session,
    *,
    case_id: str,
    actor_id: str,
    actor_role: str,
    purpose: str,
    output_root: Path,
) -> EvidenceExportRow:
    case = db.query(CaseRef).filter(CaseRef.id == case_id).first()
    if not case:
        raise ValueError("Case not found")

    export_id = f"exp-{uuid4().hex[:10]}"
    exp_dir = output_root / export_id
    exp_dir.mkdir(parents=True, exist_ok=True)

    convs = db.query(ConversationRow).filter(ConversationRow.case_id == case_id).all()
    conv_ids = [c.id for c in convs]
    msgs = (
        db.query(MessageRow)
        .filter(MessageRow.conversation_id.in_(conv_ids))
        .order_by(MessageRow.sent_at.asc())
        .all()
        if conv_ids else []
    )
    inds = db.query(ExtractedIndicatorRow).filter(ExtractedIndicatorRow.case_id == case_id).all()
    ind_ids = [i.id for i in inds]
    cors = (
        db.query(CorrelationRow)
        .filter(CorrelationRow.ind_a_id.in_(ind_ids) | CorrelationRow.ind_b_id.in_(ind_ids))
        .all()
        if ind_ids else []
    )
    profs = db.query(ProfileRow).filter(ProfileRow.case_id == case_id).all()

    # 1. Immutable raw messages JSON (kept separate from AI summaries)
    raw_path = exp_dir / "raw_messages.json"
    raw_data = [
        {
            "id": m.id,
            "conversation_id": m.conversation_id,
            "direction": m.direction,
            "platform_msg_id": m.platform_msg_id,
            "body": m.body,
            "sent_at": str(m.sent_at),
            "is_ai": m.is_ai,
            "sha256": m.sha256,
        }
        for m in msgs
    ]
    raw_path.write_text(json.dumps(raw_data, indent=2), encoding="utf-8")

    # 2. Structured CSV of extracted indicators
    csv_path = exp_dir / "indicators.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "conversation_id", "message_id", "type", "raw_value", "norm_value", "classification", "status"])
        for i in inds:
            w.writerow([i.id, i.conversation_id, i.message_id, i.indicator_type, i.raw_value, i.norm_value, i.classification, i.status])

    # 3. Structured XLSX workbook (indicators + correlations)
    xlsx_path = exp_dir / "investigation_records.xlsx"
    wb = Workbook()
    ws_ind = wb.active
    ws_ind.title = "Indicators"
    ws_ind.append(["ID", "Conversation", "Message ID", "Type", "Raw", "Normalised", "Classification", "Status"])
    for i in inds:
        ws_ind.append([i.id, i.conversation_id, i.message_id, i.indicator_type, i.raw_value, i.norm_value, i.classification, i.status])
    ws_cor = wb.create_sheet("Correlations")
    ws_cor.append(["ID", "Indicator A", "Indicator B", "Match Type", "Score", "State", "Explanation"])
    for c in cors:
        ws_cor.append([c.id, c.ind_a_id, c.ind_b_id, c.match_type, c.score, c.state, c.explanation])
    wb.save(xlsx_path)

    # 4. PDF Investigation Report
    pdf_path = exp_dir / "investigation_report.pdf"
    c = canvas.Canvas(str(pdf_path), pagesize=A4)
    y = 800
    c.setFont("Helvetica-Bold", 13)
    c.drawString(40, y, f"TN Police Cyber Crime Wing — P3 Investigation Report ({case.complaint_ref})")
    y -= 20
    c.setFont("Helvetica", 9)
    c.drawString(40, y, "NOTICE: Investigative intelligence only. Does not determine guilt or conclusive identity.")
    y -= 16
    c.drawString(40, y, f"Case ID: {case.id} | Category: {case.category} | Target: {case.target_ident} | Exported by: {actor_id}")
    y -= 22
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, y, f"1. Summary: {len(convs)} conversation(s), {len(msgs)} raw message(s), {len(inds)} indicator(s), {len(cors)} correlation(s)")
    y -= 18
    c.setFont("Helvetica", 9)
    for i in inds[:20]:
        c.drawString(50, y, f"[{i.classification}] {i.indicator_type}: {i.norm_value} (source msg: {i.message_id})")
        y -= 13
        if y < 80:
            c.showPage()
            y = 800
    y -= 10
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, y, "2. Unverified Items & Recommended Follow-up")
    y -= 16
    c.setFont("Helvetica", 9)
    pending_cors = [x for x in cors if x.state == "PENDING"]
    c.drawString(50, y, f"- {len(pending_cors)} correlation candidate(s) pending investigator review.")
    y -= 14
    c.drawString(50, y, f"- {len(profs)} account profile(s) marked PENDING_REVIEW; verify disclosed identifiers via lawful channel.")
    c.save()

    # 5. SHA-256 Manifest
    artifacts = [raw_path, csv_path, xlsx_path, pdf_path]
    file_entries = [
        {
            "filename": p.name,
            "size_bytes": p.stat().st_size,
            "sha256": sha256_file(p),
        }
        for p in artifacts
    ]
    manifest = {
        "export_id": export_id,
        "case_id": case.id,
        "complaint_ref": case.complaint_ref,
        "actor_id": actor_id,
        "purpose": purpose,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": file_entries,
        "caveat": "SHA-256 proves files are unchanged relative to export time; not authorship or truth.",
    }
    manifest_path = exp_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    manifest_hash = sha256_file(manifest_path)
    (exp_dir / "manifest.sha256").write_text(f"{manifest_hash}  manifest.json\n", encoding="utf-8")

    exp_row = EvidenceExportRow(
        id=export_id,
        case_id=case.id,
        actor_id=actor_id,
        purpose=purpose,
        export_dir=str(exp_dir),
        manifest_sha256=manifest_hash,
        files_json=file_entries,
    )
    db.add(exp_row)
    record_audit(
        db,
        actor=actor_id,
        role=actor_role,
        action="EVIDENCE_EXPORT",
        target={"export_id": export_id, "case_id": case.id, "manifest_sha256": manifest_hash},
    )
    db.commit()
    return exp_row


def verify_export_dir(exp_dir: Path, expected_manifest_sha256: str | None = None) -> dict:
    manifest_path = exp_dir / "manifest.json"
    if not manifest_path.exists():
        return {"ok": False, "error": "manifest.json missing", "files": []}
    actual_manifest_hash = sha256_file(manifest_path)
    if expected_manifest_sha256 and actual_manifest_hash != expected_manifest_sha256:
        return {"ok": False, "error": "manifest SHA-256 mismatch", "manifest_sha256": actual_manifest_hash, "files": []}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    results = []
    all_ok = True
    for entry in manifest.get("files", []):
        p = exp_dir / entry["filename"]
        if not p.exists():
            results.append({"filename": entry["filename"], "ok": False, "reason": "missing"})
            all_ok = False
            continue
        actual = sha256_file(p)
        ok = actual == entry["sha256"]
        if not ok:
            all_ok = False
        results.append({
            "filename": entry["filename"],
            "ok": ok,
            "expected": entry["sha256"],
            "actual": actual,
        })
    return {"ok": all_ok, "manifest_sha256": actual_manifest_hash, "files": results}
