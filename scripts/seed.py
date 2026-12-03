"""Load the organiser synthetic data (units, results, claims, incident reports) into the database.
Run scripts.load_corpus afterwards for the FAQ corpus. Safe to re-run: it wipes and reloads these tables."""
import asyncio
import hashlib
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from app.dependencies.database import SessionLocal, engine
from app.models import Claim, PollingUnit, Report, Result

DATA = Path("data/synthetic")
CHUNK = 500


def clean(df: pd.DataFrame) -> list[dict]:
    df = df.astype(object).where(df.notna(), None)
    return df.to_dict("records")


def climate_risk(ward: str) -> str:
    """SYNTHETIC risk label generated deterministically per ward. Not a forecast."""
    h = int(hashlib.md5(ward.encode()).hexdigest(), 16) % 10
    return "low" if h < 5 else "medium" if h < 8 else "high"


async def insert(session, model, rows):
    for i in range(0, len(rows), CHUNK):
        await session.execute(model.__table__.insert(), rows[i:i + CHUNK])


async def main():
    units = pd.read_csv(DATA / "polling_units_synthetic.csv")
    units["climate_risk"] = units["ward"].map(climate_risk)

    results = pd.read_csv(DATA / "results_synthetic.csv")
    results.columns = [c.lower() for c in results.columns]  # votes_A -> votes_a

    claims = pd.read_json(DATA / "misinformation_claims_synthetic.jsonl", lines=True).drop(columns=["note"], errors="ignore")

    reports = pd.read_csv(DATA / "incident_reports_synthetic.csv")
    reports["timestamp"] = pd.to_datetime(reports["timestamp"]).map(lambda t: t.to_pydatetime())
    reports["status"] = "received"

    async with SessionLocal() as session:
        await session.execute(text(
            "TRUNCATE results, reports, claims, result_flags, review_items, advisories, polling_units RESTART IDENTITY CASCADE"))
        await insert(session, PollingUnit, clean(units))
        await insert(session, Result, clean(results))
        await insert(session, Claim, clean(claims))
        await insert(session, Report, clean(reports))
        await session.commit()
    print("Seed complete. Now run: python -m scripts.load_corpus  and  python -m scripts.embed_all")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
