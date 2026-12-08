"""Prints how many corpus entries exist per language and review status (for the datasheet)."""
import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings


async def main():
    engine = create_async_engine(settings.async_database_url, connect_args={"ssl": "require"})
    async with engine.connect() as conn:
        cols = (await conn.execute(text(
            "SELECT column_name FROM information_schema.columns WHERE table_name = 'corpus_docs'"))).scalars().all()
        group = [c for c in ("language", "review_status") if c in cols]
        rows = (await conn.execute(text(
            f"SELECT {', '.join(group)}, count(*) FROM corpus_docs GROUP BY {', '.join(group)} ORDER BY 1"))).all()
    await engine.dispose()
    for r in rows:
        print(*r)


asyncio.run(main())
