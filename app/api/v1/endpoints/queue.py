import hashlib
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.security import require_admin
from app.dependencies.database import get_db
from app.models import Advisory, Report, ResultFlag, ReviewItem
from app.schemas.common import ResolveRequest

router = APIRouter()


@router.get("/queue")
async def queue(status: str = "open", module: str | None = None, pu_id: str | None = None, limit: int = 50,
                db: AsyncSession = Depends(get_db)):
    q = select(ReviewItem).where(ReviewItem.status == status)
    if module:
        q = q.where(ReviewItem.source_module == module)
    if pu_id:
        q = q.where(ReviewItem.pu_id == pu_id)
    rows = (await db.execute(q.order_by(ReviewItem.priority.desc(), ReviewItem.created_at.desc()).limit(min(limit, 200)))).scalars().all()
    counts = {m: n for m, n in (await db.execute(
        select(ReviewItem.source_module, func.count()).where(ReviewItem.status == "open").group_by(ReviewItem.source_module))).all()}
    return {"open_by_module": counts,
            "items": [{"id": i.id, "module": i.source_module, "pu_id": i.pu_id, "priority": round(i.priority, 2),
                       "summary": i.summary, "status": i.status} for i in rows]}


@router.post("/queue/{item_id}/resolve", dependencies=[Depends(require_admin)])
async def resolve(item_id: int, body: ResolveRequest, db: AsyncSession = Depends(get_db)):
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
            await db.execute(update(Advisory).where(Advisory.pu_id == item.pu_id, Advisory.kind == "verification",
                                                    Advisory.source == "claim_desk").values(active=False))
        if item.source_module == "result" and item.pu_id:
            await db.execute(update(ResultFlag).where(ResultFlag.pu_id == item.pu_id, ResultFlag.status == "open").values(status="reviewed"))
    if item.source_module == "observe":
        rep = await db.get(Report, item.ref_id)
        if rep:
            rep.status = "under_review" if followup else "handled"
    await audit.append(db, "reviewer", "queue_decision", {
        "item_id": item.id, "module": item.source_module, "decision": body.decision,
        "note_hash": hashlib.sha256(body.note.encode()).hexdigest()[:12]})
    await db.commit()
    return {"id": item.id, "status": item.status, "decision": body.decision}
