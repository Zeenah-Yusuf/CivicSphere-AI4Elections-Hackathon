import asyncio
import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.core.config import settings
from app.core.guardrails import check_input
from app.core.privacy import keyed_hash
from app.dependencies.database import SessionLocal
from app.ml.embeddings import encode
from app.models import Advisory, Claim, PollingUnit, ReviewItem

_idx: dict = {"M": None, "meta": []}
NOTE = "Similarity to previously reviewed synthetic claims. This is not a verdict; a fact-checker decides."


async def load_index() -> None:
    async with SessionLocal() as s:
        rows = (await s.execute(select(Claim.claim_id, Claim.label, Claim.embedding))).all()
    rows = [r for r in rows if isinstance(r.embedding, list)]
    if rows:
        _idx["M"] = np.array([r.embedding for r in rows], dtype=np.float32)
        _idx["meta"] = [(r.claim_id, r.label) for r in rows]


async def submit(db: AsyncSession, req: dict) -> dict:
    chk = check_input(req["text"], req["language"])
    if not chk.ok:
        return {"status": "rejected", "reason": chk.reason}
    pu = req.get("pu_id")
    if pu and await db.get(PollingUnit, pu) is None:
        return {"status": "rejected", "reason": "unknown_pu"}
    qhash = keyed_hash(chk.text)

    neighbors = []
    if _idx["M"] is not None:
        q = (await asyncio.to_thread(encode, [chk.text]))[0]
        sims = _idx["M"] @ q
        for i in np.argsort(-sims)[:3]:
            neighbors.append({"claim_id": _idx["meta"][i][0], "label": _idx["meta"][i][1], "similarity": round(float(sims[i]), 3)})
    matched = [n for n in neighbors if n["similarity"] >= settings.CLAIM_SIM_THRESHOLD]
    suggested = None
    if matched:
        votes: dict[str, float] = {}
        for n in matched:
            votes[n["label"]] = votes.get(n["label"], 0.0) + n["similarity"]
        suggested = max(votes, key=votes.get)
    risky = suggested in ("false", "misleading")
    priority = round(min(1.0, 0.5 * req["spread_estimate"] / 100 + 0.2 * float(req["media_attached"])
                         + (0.3 if risky else 0.15 if suggested is None else 0.0)), 3)

    item = ReviewItem(source_module="claim", ref_id=qhash, pu_id=pu, priority=priority,
                      summary=f"Claim ({req['language']}, {req['channel']}): {chk.text[:100]}")
    db.add(item)
    await db.flush()

    if pu and priority >= 0.6:
        exists = (await db.execute(select(Advisory.id).where(
            Advisory.pu_id == pu, Advisory.kind == "verification", Advisory.active.is_(True)))).first()
        if not exists:
            db.add(Advisory(pu_id=pu, kind="verification", source="claim_desk",
                            message="A claim about this polling unit is awaiting review. Confirm through INEC's official channels before acting on it."))

    await audit.append(db, "claim_desk", "claim_received", {
        "query_hash": qhash, "language": req["language"], "suggested": suggested or "",
        "priority_milli": int(priority * 1000), "review_item": item.id})
    await db.commit()
    from app.core.privacy import delete_code
    return {"status": "queued", "review_item_id": item.id, "upload_token": delete_code(f"claim-{item.id}"), "priority": priority, "suggested_label": suggested,
            "similar_claims": neighbors, "note": NOTE}
