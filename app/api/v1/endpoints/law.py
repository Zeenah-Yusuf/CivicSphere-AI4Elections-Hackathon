from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.config import settings
from app.core.guardrails import check_input
from app.core.privacy import keyed_hash
from app.dependencies.database import get_db
from app.schemas.law import LawSearchRequest, LawSearchResponse
from app.services import law_service

router = APIRouter()


@router.post("/law/search", response_model=LawSearchResponse)
async def law_search(req: LawSearchRequest, db: AsyncSession = Depends(get_db)):
    """Sections of the Electoral Act 2026, word for word, that best match the question. No AI-written text."""
    chk = check_input(req.text, req.language)
    if not chk.ok:
        res = {"status": "refused", "results": [], "pdf_url": settings.LAW_PDF_URL, "reason": chk.reason}
    else:
        res = await law_service.search(chk.text, req.language)
    await audit.append(db, "law_search", res["status"], {
        "query_hash": keyed_hash(chk.text), "language": req.language,
        "sections": ",".join(str(r["section"]) for r in res["results"]), "reason": res.get("reason") or ""})
    await db.commit()
    return res
