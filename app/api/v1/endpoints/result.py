from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_admin
from app.dependencies.database import get_db
from app.models import ResultFlag
from app.schemas.result import RecordCheck
from app.services import result_service

router = APIRouter()


@router.post("/result/check")
async def check(rec: RecordCheck):
    return {"flags": result_service.analyze_one(rec.model_dump()), "note": result_service.NOTE}


@router.post("/result/scan", dependencies=[Depends(require_admin)])
async def scan(db: AsyncSession = Depends(get_db)):
    return await result_service.scan_all(db)


@router.get("/result/flags")
async def flags(unit: str | None = None, priority: str | None = None, limit: int = 50, db: AsyncSession = Depends(get_db)):
    q = select(ResultFlag).where(ResultFlag.status == "open")
    if unit:
        q = q.where(ResultFlag.pu_id == unit)
    if priority == "high":
        q = q.where(ResultFlag.rule != "statistical_outlier")
    elif priority == "low":
        q = q.where(ResultFlag.rule == "statistical_outlier")
    rows = (await db.execute(q.order_by(ResultFlag.score.desc()).limit(min(limit, 200)))).scalars().all()
    return {"items": [{"pu_id": r.pu_id, "rule": r.rule, "score": r.score,
                       "priority": "low" if r.rule == "statistical_outlier" else "high",
                       "explanation": r.explanation, "benign_explanations": r.benign_explanations} for r in rows],
            "note": result_service.NOTE}
