from fastapi import APIRouter

from app.api.v1.endpoints import claim, evidence, geo, health, law, observe, queue, result, verify, voice, voter

api_router = APIRouter()
for m, tag in ((health, "health"), (verify, "shield"), (voter, "voter"), (voice, "voice"), (geo, "spine"),
               (claim, "claim-desk"), (result, "result-checker"), (observe, "observe"), (evidence, "evidence"), (queue, "review-queue"),
               (law, "law")):
    api_router.include_router(m.router, tags=[tag])
