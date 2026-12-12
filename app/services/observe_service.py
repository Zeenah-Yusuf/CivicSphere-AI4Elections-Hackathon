import hashlib
import re
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.config import settings
from app.core.guardrails import PII
from app.core.privacy import delete_code, verify_delete_code
from app.ml import triage
from app.services import evidence_service
from app.models import PollingUnit, Report, ReviewItem


def _scrub(text: str) -> str:
    for pattern, repl in PII:
        text = pattern.sub(repl, text)
    return text.strip()[:1000]


def _ts(value: str | None) -> datetime:
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc).replace(tzinfo=None) if dt.tzinfo else dt
    except Exception:
        return datetime.utcnow()


SAFETY_CATEGORIES = {"intimidation"}


async def _flag_cluster(db: AsyncSession, pu_id: str) -> None:
    """Several open reports from one polling unit in a short time: move them to the top of the reviewer queue
    and label them. Reviewers still decide what to do; nothing is sent to anyone automatically."""
    since = datetime.utcnow() - timedelta(hours=settings.CLUSTER_WINDOW_HOURS)
    items = (await db.execute(select(ReviewItem).where(
        ReviewItem.source_module == "observe", ReviewItem.pu_id == pu_id, ReviewItem.status == "open",
        ReviewItem.created_at >= since))).scalars().all()
    n = len(items)
    if n < settings.CLUSTER_MIN:
        return
    label = f"[Cluster: {n} open reports at this unit in {settings.CLUSTER_WINDOW_HOURS} h] "
    for it in items:
        it.priority = max(it.priority, 1.0)
        it.summary = label + re.sub(r"^\[Cluster: [^\]]*\] ", "", it.summary)
    await db.flush()
    await audit.append(db, "observe", "report_cluster", {"pu_id": pu_id, "open_reports": n})


async def file_report(db: AsyncSession, op: dict) -> dict:
    h = hashlib.sha256(op["operation_id"].encode()).hexdigest()
    incident_id, receipt = "OBS-" + h[:16], "RCPT-" + h[:10].upper()
    existing = await db.get(Report, incident_id)
    if existing:
        return {"operation_id": op["operation_id"], "status": "duplicate", "receipt": existing.receipt_code,
                "delete_code": delete_code(existing.incident_id)}
    unit = await db.get(PollingUnit, op["pu_id"])
    if unit is None:
        return {"operation_id": op["operation_id"], "status": "rejected", "reason": "unknown_pu"}

    desc = _scrub(op["description"])
    if op.get("severity_hint") is not None:
        severity = op["severity_hint"]
    else:
        severity = triage.predict(op["category"], desc)[0]
    if op["category"] in SAFETY_CATEGORIES:
        severity = max(severity, 3)  # threats to people always reach reviewers early

    db.add(Report(incident_id=incident_id, timestamp=_ts(op.get("client_timestamp")), state=unit.state, lga=unit.lga,
                  pu_id=unit.pu_id, category=op["category"], description=desc, severity_0_4=severity,
                  reporter_type="citizen", verified=False, has_photo_evidence=bool(op.get("has_photo_evidence")),
                  status="received", receipt_code=receipt))
    db.add(ReviewItem(source_module="observe", ref_id=incident_id, pu_id=unit.pu_id, priority=severity / 4,
                      summary=f"{op['category']} (severity {severity}): {desc[:100]}"))
    await db.flush()
    await audit.append(db, "observe", "report_filed", {
        "incident_id": incident_id, "pu_id": unit.pu_id, "category": op["category"], "severity": severity})
    await _flag_cluster(db, unit.pu_id)
    return {"operation_id": op["operation_id"], "status": "accepted", "receipt": receipt, "severity": severity,
            "delete_code": delete_code(incident_id)}


async def delete_report(db: AsyncSession, receipt: str, code: str) -> dict:
    """Lets the reporter delete their own report with the receipt and delete code. Same answer for unknown receipt and wrong code."""
    r = (await db.execute(select(Report).where(Report.receipt_code == receipt))).scalar_one_or_none()
    if r is None or not verify_delete_code(r.incident_id, code):
        return {"status": "not_found_or_invalid_code"}
    await db.execute(delete(ReviewItem).where(ReviewItem.source_module == "observe", ReviewItem.ref_id == r.incident_id))
    photos = await evidence_service.delete_for(db, "observe", r.incident_id)
    await audit.append(db, "observe", "report_deleted", {"incident_id": r.incident_id, "photos_deleted": photos})
    await db.delete(r)
    await db.flush()
    return {"status": "deleted"}
