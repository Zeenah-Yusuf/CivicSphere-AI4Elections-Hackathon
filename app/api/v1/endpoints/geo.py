from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.models import PollingUnit, ReviewItem
from app.services.climate_service import advisories_for

router = APIRouter()
NOTE = "SIMULATED data from the organiser synthetic pack, not real INEC units."


def _unit(u: PollingUnit) -> dict:
    return {"pu_id": u.pu_id, "state": u.state, "lga": u.lga, "ward": u.ward, "settlement": u.settlement,
            "registered_voters": u.registered_voters, "accessible_venue": u.accessible_venue,
            "has_grid_power": u.has_grid_power, "network_coverage": u.network_coverage,
            "distance_to_lga_hq_km": u.distance_to_lga_hq_km, "climate_risk": u.climate_risk}


@router.get("/geo/states")
async def states(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(PollingUnit.state).distinct().order_by(PollingUnit.state))).scalars().all()
    return {"items": rows, "note": NOTE}


@router.get("/geo/lgas")
async def lgas(state: str, db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(PollingUnit.lga).where(PollingUnit.state == state).distinct().order_by(PollingUnit.lga))).scalars().all()
    return {"items": rows, "note": NOTE}


@router.get("/geo/wards")
async def wards(lga: str, db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(PollingUnit.ward).where(PollingUnit.lga == lga).distinct().order_by(PollingUnit.ward))).scalars().all()
    return {"items": rows, "note": NOTE}


@router.get("/units")
async def units(ward: str, db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(PollingUnit).where(PollingUnit.ward == ward).order_by(PollingUnit.pu_id).limit(100))).scalars().all()
    return {"items": [_unit(u) for u in rows], "note": NOTE}


@router.get("/units/{pu_id}/spine")
async def spine(pu_id: str, db: AsyncSession = Depends(get_db)):
    u = await db.get(PollingUnit, pu_id)
    if u is None:
        raise HTTPException(404, "unknown_unit")
    items = (await db.execute(select(ReviewItem).where(ReviewItem.pu_id == pu_id, ReviewItem.status == "open")
                              .order_by(ReviewItem.priority.desc()).limit(20))).scalars().all()
    return {"unit": _unit(u), "advisories": await advisories_for(db, pu_id),
            "open_items": [{"id": i.id, "module": i.source_module, "priority": round(i.priority, 2), "summary": i.summary} for i in items],
            "note": NOTE}
