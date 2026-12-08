import hashlib

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.config import settings
from app.dependencies.database import get_db
from app.models import PollingUnit, Report
from app.schemas.observe import DeleteRequest, ReportOp, SyncRequest
from app.services import observe_service
from app.services.privacy_gate import suppress_small

router = APIRouter()


@router.post("/report")
async def report(op: ReportOp, db: AsyncSession = Depends(get_db)):
    res = await observe_service.file_report(db, op.model_dump())
    await db.commit()
    return res


@router.post("/sync")
async def sync(req: SyncRequest, db: AsyncSession = Depends(get_db)):
    results = [await observe_service.file_report(db, op.model_dump()) for op in req.operations]
    await audit.append(db, "sync", "batch_processed", {
        "client_hash": hashlib.sha256(req.client_id.encode()).hexdigest()[:12], "count": len(results)})
    await db.commit()
    return {"accepted": [r["operation_id"] for r in results if r["status"] == "accepted"],
            "duplicates": [r["operation_id"] for r in results if r["status"] == "duplicate"],
            "rejected": [{"operation_id": r["operation_id"], "reason": r["reason"]} for r in results if r["status"] == "rejected"],
            "receipts": {r["operation_id"]: r["receipt"] for r in results if "receipt" in r},
            "delete_codes": {r["operation_id"]: r["delete_code"] for r in results if "delete_code" in r}}


@router.post("/report/delete")
async def delete_report(req: DeleteRequest, db: AsyncSession = Depends(get_db)):
    res = await observe_service.delete_report(db, req.receipt, req.delete_code)
    await db.commit()
    if res["status"] != "deleted":
        raise HTTPException(404, "not_found_or_invalid_code")
    return res


@router.get("/receipt/{code}")
async def receipt(code: str, db: AsyncSession = Depends(get_db)):
    r = (await db.execute(select(Report).where(Report.receipt_code == code))).scalar_one_or_none()
    if r is None:
        raise HTTPException(404, "unknown_receipt")
    return {"receipt": code, "status": r.status, "category": r.category, "severity": r.severity_0_4,
            "outcome_note": r.outcome_note, "updated_at": (r.updated_at.isoformat() if r.updated_at else None), "received_at": r.timestamp.isoformat()}


@router.get("/observe/summary")
async def summary(db: AsyncSession = Depends(get_db)):
    q = (select(PollingUnit.ward, Report.category, func.count()).select_from(Report)
         .join(PollingUnit, PollingUnit.pu_id == Report.pu_id).group_by(PollingUnit.ward, Report.category))
    rows = [{"ward": w, "category": c, "count": n} for w, c, n in (await db.execute(q)).all()]
    return {"k": settings.K_ANON, "cells": suppress_small(rows)}
