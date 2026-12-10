"""Creates the evidence_photos table. Safe to run more than once."""
import asyncio

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings

SQL = [
    """CREATE TABLE IF NOT EXISTS evidence_photos (
        photo_id VARCHAR(32) PRIMARY KEY,
        module VARCHAR(20) NOT NULL,
        ref_id VARCHAR(40) NOT NULL,
        review_item_id INTEGER NOT NULL,
        size_bytes INTEGER NOT NULL,
        width INTEGER NOT NULL,
        height INTEGER NOT NULL,
        created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT now())""",
    "CREATE INDEX IF NOT EXISTS ix_evidence_photos_item ON evidence_photos (review_item_id)",
    "CREATE INDEX IF NOT EXISTS ix_evidence_photos_ref ON evidence_photos (module, ref_id)",
]


async def main():
    engine = create_async_engine(settings.async_database_url, connect_args={"ssl": "require"})
    async with engine.begin() as conn:
        for stmt in SQL:
            await conn.execute(text(stmt))
        n = (await conn.execute(text("SELECT count(*) FROM evidence_photos"))).scalar_one()
    await engine.dispose()
    print(f"evidence_photos table ready ({n} photos)")


asyncio.run(main())
