"""Create all tables in an EMPTY database (not needed if your Neon database already has them)."""
import asyncio

from app.dependencies.database import engine
from app.models import Base


async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables ready:", ", ".join(sorted(Base.metadata.tables)))
    await engine.dispose()


asyncio.run(main())
