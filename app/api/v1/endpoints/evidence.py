"""Photo evidence: upload by the reporter, viewing by reviewers only."""
import asyncio
import re

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.config import settings
from app.core.privacy import delete_code, verify_delete_code
from app.core.security import require_admin
from app.dependencies.database import get_db
from app.models import EvidencePhoto, Report, ReviewItem
from app.services import evidence_service as ev

router = APIRouter()
NOTE = "Location and camera details were removed from the photo. Only reviewers can see it."


def claim_upload_token(review_item_id: int) -> str:
    return delete_code(f"claim-{review_item_id}")


async def _read(photo: UploadFile) -> tuple[bytes, int, int]:
    data = await photo.read(settings.MAX_PHOTO_BYTES + 1)
    if len(data) > settings.MAX_PHOTO_BYTES:
        raise HTTPException(413, "photo_too_large")
    try:
        return await asyncio.to_thread(ev.clean_image, data)
    except ValueError as e:
        raise HTTPException(422, str(e))


async def _save(db, module: str, ref_id: str, item_id: int, photo: UploadFile) -> dict:
    if await ev.count(db, item_id) >= settings.MAX_PHOTOS_PER_ITEM:
        raise HTTPException(409, "photo_limit_reached")
    jpeg, w, h = await _read(photo)
    pid = await ev.store(db, module, ref_id, item_id, jpeg, w, h)
    await audit.append(db, "evidence", "photo_stored", {"module": module, "review_item": item_id, "photo": pid})
    n = await ev.count(db, item_id)
    await db.commit()
    return {"status": "stored", "photo_id": pid, "photos": n, "max_photos": settings.MAX_PHOTOS_PER_ITEM, "note": NOTE}


@router.post("/report/photo")
async def report_photo(receipt: str = Form(...), delete_code: str = Form(...), photo: UploadFile = File(...),
                       db: AsyncSession = Depends(get_db)):
    """The receipt and delete code prove the photo comes from the person who filed the report."""
    rep = (await db.execute(select(Report).where(Report.receipt_code == receipt.strip()))).scalar_one_or_none()
    if rep is None or not verify_delete_code(rep.incident_id, delete_code):
        raise HTTPException(404, "not_found_or_invalid_code")
    item = (await db.execute(select(ReviewItem).where(
        ReviewItem.source_module == "observe", ReviewItem.ref_id == rep.incident_id))).scalars().first()
    if item is None:
        raise HTTPException(404, "not_found_or_invalid_code")
    rep.has_photo_evidence = True
    return await _save(db, "observe", rep.incident_id, item.id, photo)


@router.post("/claim/photo")
async def claim_photo(review_item_id: int = Form(...), upload_token: str = Form(...), photo: UploadFile = File(...),
                      db: AsyncSession = Depends(get_db)):
    """The upload_token comes from the POST /v1/claim response."""
    item = await db.get(ReviewItem, review_item_id)
    if item is None or item.source_module != "claim" or \
            not verify_delete_code(f"claim-{review_item_id}", upload_token):
        raise HTTPException(404, "not_found_or_invalid_code")
    return await _save(db, "claim", item.ref_id, item.id, photo)


@router.get("/queue/{item_id}/photos", dependencies=[Depends(require_admin)])
async def list_photos(item_id: int, db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(EvidencePhoto).where(EvidencePhoto.review_item_id == item_id)
                             .order_by(EvidencePhoto.created_at))).scalars().all()
    return {"items": [{"photo_id": r.photo_id, "width": r.width, "height": r.height,
                       "created_at": r.created_at.isoformat() if r.created_at else None} for r in rows]}


@router.get("/evidence/{photo_id}", dependencies=[Depends(require_admin)])
async def get_photo(photo_id: str, db: AsyncSession = Depends(get_db)):
    if not re.fullmatch(r"[0-9a-f]{32}", photo_id) or await db.get(EvidencePhoto, photo_id) is None:
        raise HTTPException(404, "unknown_photo")
    path = ev.folder() / f"{photo_id}.jpg"
    if not path.exists():
        raise HTTPException(404, "unknown_photo")
    return FileResponse(path, media_type="image/jpeg",
                        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})
