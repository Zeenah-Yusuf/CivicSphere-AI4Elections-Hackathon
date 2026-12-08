import os
from dotenv import load_dotenv
load_dotenv()
import psycopg2, time

url = os.getenv('DATABASE_URL').replace('postgresql+asyncpg://', 'postgresql://')
print("Connecting sync...")
start = time.time()
conn = psycopg2.connect(url, connect_timeout=30)
print(f"CONNECTED in {time.time()-start:.1f}s")
cur = conn.cursor()
cur.execute("select 1")
print(cur.fetchone())
conn.close()