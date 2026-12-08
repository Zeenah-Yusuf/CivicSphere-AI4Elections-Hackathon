"""Adds outcome_note and updated_at to reports. Safe to run more than once."""
import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings

SQL = [
    "ALTER TABLE reports ADD COLUMN IF NOT EXISTS outcome_note TEXT",
    "ALTER TABLE reports ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITHOUT TIME ZONE",
]


async def main():
    engine = create_async_engine(settings.async_database_url, connect_args={"ssl": "require"})
    async with engine.begin() as conn:
        for stmt in SQL:
            await conn.execute(text(stmt))
        cols = (await conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = 'reports' AND column_name IN ('outcome_note', 'updated_at')"))).scalars().all()
    await engine.dispose()
    print("columns present:", sorted(cols))


asyncio.run(main())
