import asyncio, asyncpg, os, time
from dotenv import load_dotenv
load_dotenv()
async def main():
    url = os.getenv('DATABASE_URL').replace('postgresql+asyncpg://', 'postgresql://')
    print("Connecting with 60s timeout...")
    start = time.time()
    try:
        conn = await asyncpg.connect(url, timeout=60, command_timeout=60)
        print(f"CONNECTED in {time.time()-start:.1f}s")
        print("SELECT 1 =", await conn.fetchval("select 1"))
        await conn.close()
    except Exception as e:
        print(f"FAILED after {time.time()-start:.1f}s")
        print(type(e).__name__, e)

asyncio.run(main())