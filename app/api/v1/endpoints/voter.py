from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.pipeline.orchestrator import handle
from app.schemas.voter import AskRequest, AskResponse
from app.services.audio import audio_url

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
async def ask(req: AskRequest, db: AsyncSession = Depends(get_db)):
    res = await handle(db, req.text, req.language, pu_id=req.pu_id)
    res["audio_url"] = audio_url(res)
    return res
