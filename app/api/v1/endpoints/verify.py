from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import verify
from app.dependencies.database import get_db

router = APIRouter()


@router.get("/verify-chain")
async def verify_chain(db: AsyncSession = Depends(get_db)):
    return await verify(db)
