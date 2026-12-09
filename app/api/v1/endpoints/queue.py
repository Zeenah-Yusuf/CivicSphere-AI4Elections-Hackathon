import hashlib
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.security import require_admin
from app.dependencies.database import get_db
from app.models import Advisory, EvidencePhoto, Report, ResultFlag, ReviewItem
from app.schemas.common import ResolveRequest

router = APIRouter()

DECISIONS = {"confirmed", "dismissed", "needs_followup"}


@router.get("/queue", dependencies=[Depends(require_admin)])
async def queue(status: str = "open", module: str | None = None, pu_id: str | None = None, limit: int = 50,
                db: AsyncSession = Depends(get_db)):
    q = select(ReviewItem).where(ReviewItem.status == status)
    if module:
        q = q.where(ReviewItem.source_module == module)
    if pu_id:
        q = q.where(ReviewItem.pu_id == pu_id)
    rows = (await db.execute(
        q.order_by(ReviewItem.priority.desc(), ReviewItem.created_at.desc()).limit(min(limit, 200)))).scalars().all()

    counts = {m: n for m, n in (await db.execute(
        select(ReviewItem.source_module, func.count())
        .where(ReviewItem.status == "open").group_by(ReviewItem.source_module))).all()}

    report_ids = [i.ref_id for i in rows if i.source_module == "observe" and i.ref_id]
    reports = {}
    if report_ids:
        found = await db.execute(select(Report.incident_id, Report.receipt_code, Report.category, Report.status)
                                 .where(Report.incident_id.in_(report_ids)))
        reports = {r.incident_id: r for r in found.all()}

    photo_counts = {}
    if rows:
        photo_counts = {k: n for k, n in (await db.execute(
            select(EvidencePhoto.review_item_id, func.count()).where(EvidencePhoto.review_item_id.in_([i.id for i in rows]))
            .group_by(EvidencePhoto.review_item_id))).all()}

    items = []
    for i in rows:
        entry = {"id": i.id, "module": i.source_module, "pu_id": i.pu_id,
                 "priority": round(i.priority, 2), "summary": i.summary, "status": i.status,
                 "photo_count": photo_counts.get(i.id, 0)}
        rep = reports.get(i.ref_id) if i.source_module == "observe" else None
        if rep is not None:
            entry.update({"receipt": rep.receipt_code, "category": rep.category, "report_status": rep.status})
        items.append(entry)
    return {"open_by_module": counts, "items": items}


@router.post("/queue/{item_id}/resolve", dependencies=[Depends(require_admin)])
async def resolve(item_id: int, body: ResolveRequest, db: AsyncSession = Depends(get_db)):
    if body.decision not in DECISIONS:
        raise HTTPException(422, "unknown_decision")
    item = await db.get(ReviewItem, item_id)
    if item is None:
        raise HTTPException(404, "unknown_item")
    if item.status != "open":
        raise HTTPException(409, "already_resolved")

    followup = body.decision == "needs_followup"
    item.reviewer_note = f"[{body.decision}] {body.note}"
    if not followup:
        item.status, item.resolved_at = "resolved", datetime.utcnow()
        if item.source_module == "claim" and item.pu_id:
            await db.execute(update(Advisory).where(
                Advisory.pu_id == item.pu_id, Advisory.kind == "verification",
                Advisory.source == "claim_desk").values(active=False))
        if item.source_module == "result" and item.pu_id:
            await db.execute(update(ResultFlag).where(
                ResultFlag.pu_id == item.pu_id, ResultFlag.status == "open").values(status="reviewed"))
    if item.source_module == "observe" and item.ref_id:
        rep = await db.get(Report, item.ref_id)
        if rep is not None:
            rep.status = "under_review" if followup else "handled"
            rep.outcome_note = body.note.strip()[:1000] or None
            rep.updated_at = datetime.utcnow()
    await audit.append(db, "reviewer", "queue_decision", {
        "item_id": item.id, "module": item.source_module, "decision": body.decision,
        "note_hash": hashlib.sha256(body.note.encode()).hexdigest()[:12]})
    await db.commit()
    return {"id": item.id, "status": item.status, "decision": body.decision}
