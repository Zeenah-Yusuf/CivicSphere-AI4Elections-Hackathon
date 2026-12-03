from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Advisory, PollingUnit


async def advisories_for(db: AsyncSession, pu_id: str) -> list[dict]:
    u = await db.get(PollingUnit, pu_id)
    if u is None:
        return []
    out = []
    if u.climate_risk in ("high", "medium"):
        out.append({"kind": "climate", "source": "synthetic_climate_layer",
                    "message": f"{u.climate_risk.capitalize()} weather/flood access risk for this simulated unit "
                               "(synthetic layer, not a forecast). Plan extra travel time."})
    if not u.accessible_venue:
        out.append({"kind": "access", "source": "unit_attributes",
                    "message": "This unit's venue is not marked accessible. Check INEC's official channels for assistance."})
    if not u.has_grid_power:
        out.append({"kind": "access", "source": "unit_attributes", "message": "No grid power recorded at this unit."})
    if u.network_coverage == "none":
        out.append({"kind": "access", "source": "unit_attributes", "message": "No mobile network recorded here; save information offline."})
    rows = (await db.execute(select(Advisory).where(Advisory.pu_id == pu_id, Advisory.active.is_(True)))).scalars().all()
    out += [{"kind": a.kind, "message": a.message, "source": a.source} for a in rows]
    return out
