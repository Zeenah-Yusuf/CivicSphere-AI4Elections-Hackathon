import hashlib
import json
from datetime import datetime

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import EvidenceLog

GENESIS = "0" * 64
LOCK_KEY = 727001


def _canonical(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_hash(prev_hash: str, actor: str, action: str, payload: dict, created_at: datetime) -> str:
    body = "|".join([prev_hash, actor, action, _canonical(payload), created_at.isoformat()])
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


async def append(session: AsyncSession, actor: str, action: str, payload: dict) -> EvidenceLog:
    """Append one entry. The caller commits."""
    await session.execute(text("SELECT pg_advisory_xact_lock(:k)"), {"k": LOCK_KEY})
    last = (await session.execute(
        select(EvidenceLog.hash).order_by(EvidenceLog.id.desc()).limit(1)
    )).scalar_one_or_none()
    prev = last or GENESIS
    payload = json.loads(_canonical(payload))
    created_at = datetime.utcnow()
    entry = EvidenceLog(
        created_at=created_at, actor=actor, action=action, payload=payload,
        prev_hash=prev, hash=compute_hash(prev, actor, action, payload, created_at),
    )
    session.add(entry)
    await session.flush()
    return entry


async def verify(session: AsyncSession, batch: int = 500) -> dict:
    expected_prev = GENESIS
    count = 0
    last_id = 0
    while True:
        rows = (await session.execute(
            select(EvidenceLog).where(EvidenceLog.id > last_id).order_by(EvidenceLog.id).limit(batch)
        )).scalars().all()
        if not rows:
            break
        for r in rows:
            if r.prev_hash != expected_prev:
                return {"valid": False, "entries_checked": count, "first_broken_id": r.id, "reason": "broken_link"}
            if compute_hash(r.prev_hash, r.actor, r.action, r.payload, r.created_at) != r.hash:
                return {"valid": False, "entries_checked": count, "first_broken_id": r.id, "reason": "content_modified"}
            expected_prev = r.hash
            count += 1
            last_id = r.id
    return {"valid": True, "entries_checked": count, "head_hash": expected_prev}
