"""Compute embeddings for the corpus and the claims and store them in the database. Run after load_corpus / seed."""
import asyncio

from sqlalchemy import select, update

from app.dependencies.database import SessionLocal, engine
from app.ml.embeddings import encode
from app.models import Claim, CorpusDoc


async def embed(s, model, key, col):
    rows = (await s.execute(select(getattr(model, key), getattr(model, col)))).all()
    vecs = encode([r[1] for r in rows])
    for r, v in zip(rows, vecs):
        await s.execute(update(model).where(getattr(model, key) == r[0]).values(embedding=[float(x) for x in v]))
    print(f"Embedded {len(rows)} rows for {model.__tablename__}")


async def main():
    async with SessionLocal() as s:
        await embed(s, CorpusDoc, "id", "question")
        await embed(s, Claim, "claim_id", "text")
        await s.commit()
    await engine.dispose()


asyncio.run(main())
