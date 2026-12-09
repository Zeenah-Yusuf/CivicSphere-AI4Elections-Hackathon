"""Photo evidence for reports and rumours.

Privacy rules (Precious, DEC-04 and DEC-06):
- Every photo is decoded and redrawn onto a blank image, so EXIF, GPS location, camera model,
  XMP and other metadata are removed. Orientation is applied first so the photo stays upright.
- Photos are resized to at most 1600 px and saved as JPEG. Anything that is not a real image is refused.
- Files are kept in a private folder that is NOT served publicly. Only reviewers can open them, with the reviewer key.
- When a reporter deletes their report with the delete code, its photos are deleted too."""
import io
import uuid
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models import EvidencePhoto

Image.MAX_IMAGE_PIXELS = 40_000_000  # refuse decompression bombs
ALLOWED = {"JPEG", "PNG", "WEBP", "MPO"}
MAX_SIDE = 1600


def folder() -> Path:
    p = Path(settings.EVIDENCE_DIR)
    p.mkdir(parents=True, exist_ok=True, mode=0o700)
    return p


def clean_image(data: bytes) -> tuple[bytes, int, int]:
    """Returns (jpeg_bytes, width, height) with all metadata removed. Raises ValueError for anything else."""
    try:
        with Image.open(io.BytesIO(data)) as probe:
            fmt = probe.format
            probe.verify()
        if fmt not in ALLOWED:
            raise ValueError("unsupported_image_type")
        with Image.open(io.BytesIO(data)) as im:
            im = ImageOps.exif_transpose(im)
            im = im.convert("RGB")
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            clean = Image.new("RGB", im.size)  # a fresh image carries no EXIF, GPS, XMP or ICC data
            clean.paste(im)
        out = io.BytesIO()
        clean.save(out, "JPEG", quality=82, optimize=True)
        return out.getvalue(), clean.width, clean.height
    except ValueError:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError):
        raise ValueError("not_an_image")


async def count(db: AsyncSession, review_item_id: int) -> int:
    return (await db.execute(select(func.count()).select_from(EvidencePhoto)
                             .where(EvidencePhoto.review_item_id == review_item_id))).scalar_one()


async def store(db: AsyncSession, module: str, ref_id: str, review_item_id: int, jpeg: bytes, w: int, h: int) -> str:
    photo_id = uuid.uuid4().hex
    path = folder() / f"{photo_id}.jpg"
    path.write_bytes(jpeg)
    path.chmod(0o600)
    db.add(EvidencePhoto(photo_id=photo_id, module=module, ref_id=ref_id, review_item_id=review_item_id,
                         size_bytes=len(jpeg), width=w, height=h))
    await db.flush()
    return photo_id


async def delete_for(db: AsyncSession, module: str, ref_id: str) -> int:
    rows = (await db.execute(select(EvidencePhoto.photo_id).where(
        EvidencePhoto.module == module, EvidencePhoto.ref_id == ref_id))).scalars().all()
    for pid in rows:
        (folder() / f"{pid}.jpg").unlink(missing_ok=True)
    await db.execute(delete(EvidencePhoto).where(EvidencePhoto.module == module, EvidencePhoto.ref_id == ref_id))
    return len(rows)
