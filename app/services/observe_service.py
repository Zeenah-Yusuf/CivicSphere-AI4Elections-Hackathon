import hashlib
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.guardrails import PII
from app.ml import triage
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


async def file_report(db: AsyncSession, op: dict) -> dict:
    h = hashlib.sha256(op["operation_id"].encode()).hexdigest()
    incident_id, receipt = "OBS-" + h[:16], "RCPT-" + h[:10].upper()
    existing = await db.get(Report, incident_id)
    if existing:
        return {"operation_id": op["operation_id"], "status": "duplicate", "receipt": existing.receipt_code}
    unit = await db.get(PollingUnit, op["pu_id"])
    if unit is None:
        return {"operation_id": op["operation_id"], "status": "rejected", "reason": "unknown_pu"}

    desc = _scrub(op["description"])
    if op.get("severity_hint") is not None:
        severity = op["severity_hint"]
    else:
        severity = triage.predict(op["category"], desc)[0]

    db.add(Report(incident_id=incident_id, timestamp=_ts(op.get("client_timestamp")), state=unit.state, lga=unit.lga,
                  pu_id=unit.pu_id, category=op["category"], description=desc, severity_0_4=severity,
                  reporter_type="citizen", verified=False, has_photo_evidence=bool(op.get("has_photo_evidence")),
                  status="received", receipt_code=receipt))
    db.add(ReviewItem(source_module="observe", ref_id=incident_id, pu_id=unit.pu_id, priority=severity / 4,
                      summary=f"{op['category']} (severity {severity}): {desc[:100]}"))
    await db.flush()
    await audit.append(db, "observe", "report_filed", {
        "incident_id": incident_id, "pu_id": unit.pu_id, "category": op["category"], "severity": severity})
    return {"operation_id": op["operation_id"], "status": "accepted", "receipt": receipt, "severity": severity}
