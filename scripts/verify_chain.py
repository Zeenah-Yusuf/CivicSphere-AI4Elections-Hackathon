import asyncio
import sys

from app.core.audit import append, verify
from app.dependencies.database import SessionLocal, engine


async def main(mode: str):
    async with SessionLocal() as s:
        if mode == "append":
            for i in range(1, 4):
                await append(s, "system", "demo_event", {"note": f"entry {i}"})
            await s.commit()
            print("Appended 3 entries.")
        print(await verify(s))
    await engine.dispose()


asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "verify"))
