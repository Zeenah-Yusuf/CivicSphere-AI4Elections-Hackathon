from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.schemas.claim import ClaimRequest
from app.services import claim_service

router = APIRouter()


@router.post("/claim")
async def claim(req: ClaimRequest, db: AsyncSession = Depends(get_db)):
    res = await claim_service.submit(db, req.model_dump())
    if res["status"] == "rejected":
        raise HTTPException(422, res["reason"])
    return res
