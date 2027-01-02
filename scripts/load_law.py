"""Loads the Electoral Act 2026, section by section, for "Look up the law", and embeds it. Safe to run again.
Content: data/law/electoral_act_2026.json (made by scripts/maintenance/parse_act.py from the official PDF).
Run from the project root:  python -m scripts.load_law    then restart the app."""
import asyncio
import json
import pathlib

from sqlalchemy import delete, select

from app.dependencies.database import SessionLocal, engine
from app.ml.embeddings import encode
from app.models import Base, LawChunk, LawSection
from app.services.law_service import chunk_section

DATA = pathlib.Path("data/law/electoral_act_2026.json")


async def main():
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    doc = rows[0]["doc"]
    # Embeddings first (a few minutes on CPU), outside any database transaction: Neon closes idle transactions.
    pieces = [(i, n, c) for i, r in enumerate(rows)
              for n, c in enumerate(chunk_section(r["section"], r["title"], r["text"]), 1)]
    print(f"embedding {len(pieces)} chunks from {len(rows)} sections...")
    vecs = encode([c for _, _, c in pieces])
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all, tables=[LawSection.__table__, LawChunk.__table__])
    async with SessionLocal() as s:
        ids = [r for (r,) in (await s.execute(select(LawSection.id).where(LawSection.doc == doc))).all()]
        if ids:
            await s.execute(delete(LawChunk).where(LawChunk.section_id.in_(ids)))
            await s.execute(delete(LawSection).where(LawSection.doc == doc))
        secs = [LawSection(doc=r["doc"], section=r["section"], title=r["title"], part=r["part"], page=r["page"],
                           text=r["text"]) for r in rows]
        s.add_all(secs)
        await s.flush()
        s.add_all([LawChunk(section_id=secs[i].id, chunk_no=n, text=c, embedding=[float(x) for x in v])
                   for (i, n, c), v in zip(pieces, vecs)])
        await s.commit()
    await engine.dispose()
    print(f"loaded {len(rows)} sections of the {doc} as {len(pieces)} searchable chunks. Next: restart the app")


asyncio.run(main())
