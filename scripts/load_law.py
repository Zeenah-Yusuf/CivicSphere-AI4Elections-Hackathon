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
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all, tables=[LawSection.__table__, LawChunk.__table__])
    async with SessionLocal() as s:
        doc = rows[0]["doc"]
        ids = [r for (r,) in (await s.execute(select(LawSection.id).where(LawSection.doc == doc))).all()]
        if ids:
            await s.execute(delete(LawChunk).where(LawChunk.section_id.in_(ids)))
            await s.execute(delete(LawSection).where(LawSection.doc == doc))
        texts, owners = [], []
        for r in rows:
            sec = LawSection(doc=r["doc"], section=r["section"], title=r["title"], part=r["part"], page=r["page"],
                             text=r["text"])
            s.add(sec)
            await s.flush()
            for i, c in enumerate(chunk_section(r["section"], r["title"], r["text"]), 1):
                texts.append(c); owners.append((sec.id, i))
        vecs = encode(texts)
        s.add_all([LawChunk(section_id=sid, chunk_no=i, text=t, embedding=[float(x) for x in v])
                   for (sid, i), t, v in zip(owners, texts, vecs)])
        await s.commit()
    await engine.dispose()
    print(f"loaded {len(rows)} sections of the {doc} as {len(texts)} searchable chunks. Next: restart the app")


asyncio.run(main())
