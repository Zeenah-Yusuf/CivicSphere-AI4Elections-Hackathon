from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.dependencies.database import get_db
from app.pipeline.orchestrator import handle
from app.pipeline.router import suggest_page
from app.schemas.voter import Lang
from app.services import stt_service
from app.services.audio import audio_url

router = APIRouter()


@router.post("/voice/ask")
async def voice_ask(audio: UploadFile = File(...), language: Lang = Form("en"), pu_id: str | None = Form(None),
                    db: AsyncSession = Depends(get_db)):
    if not settings.STT_ENABLED:
        raise HTTPException(503, "stt_disabled")
    data = await audio.read()
    if len(data) > settings.MAX_AUDIO_BYTES:
        raise HTTPException(413, "audio_too_large")
    try:
        transcript, stt_engine = await stt_service.transcribe_with_engine(data, language)
    except ValueError:
        raise HTTPException(422, "undecodable_audio")
    if not transcript:
        raise HTTPException(422, "no_speech_detected")
    res = await handle(db, transcript, language, pu_id=pu_id)
    return {**res, "transcript": transcript, "stt_engine": stt_engine, "audio_url": audio_url(res),
            "confirm_transcript": language in ("ha", "yo", "ig") or stt_engine != "yarngpt"}


@router.post("/voice/transcribe")
async def voice_transcribe(audio: UploadFile = File(...), language: str = Form("en")):
    if not settings.STT_ENABLED:
        raise HTTPException(503, "stt_disabled")
    data = await audio.read()
    if len(data) > settings.MAX_AUDIO_BYTES:
        raise HTTPException(413, "audio_too_large")
    try:
        transcript, stt_engine = await stt_service.transcribe_with_engine(data, language)
    except ValueError:
        raise HTTPException(422, "undecodable_audio")
    if not transcript:
        raise HTTPException(422, "no_speech_detected")
    return {"transcript": transcript, "stt_engine": stt_engine, "language": language,
            "next_page": suggest_page(transcript)}
