"""Shows the top 3 matches for every third-set question the app gets wrong or refuses, and lists the
answer entries. Changes nothing. Run on the VM from ~/apps/civicsphere:  python -m scripts.diag_third"""
import asyncio

import pandas as pd
from sqlalchemy import select

from app.core.config import settings
from app.dependencies.database import SessionLocal, engine
from app.ml.embeddings import encode_query
from app.models import CorpusDoc
from app.services import voter_service as vs


async def main():
    await vs.load_index()
    async with SessionLocal() as s:
        rows = (await s.execute(select(CorpusDoc).where(CorpusDoc.language == "en", CorpusDoc.answer.isnot(None))
                                .order_by(CorpusDoc.faq_id))).scalars().all()
        print("ENTRIES")
        for r in rows:
            print(f"  {r.faq_id}: {r.question}")
    await engine.dispose()

    df = pd.read_csv("data/tests/third_set.csv").fillna("")
    print("\nFAILURES (expected | top 3 with scores)")
    for r in df.itertuples():
        exp = "NONE" if r.expected.strip().upper() == "REFUSE" else r.expected.strip()
        q = encode_query(r.question)
        sims = vs._index["matrix"] @ q
        best = {}
        for c, sc in zip(vs._index["candidates"], sims):
            k = c.faq_id.split("#")[0]
            best[k] = max(best.get(k, -1.0), float(sc))
        ranked = sorted(best.items(), key=lambda kv: kv[1], reverse=True)
        top_id, top = ranked[0]
        real = [kv for kv in ranked if not kv[0].startswith("OOS-")]
        margin = top - real[1][1]
        answered = (not top_id.startswith("OOS-")) and top >= settings.SIM_THRESHOLD and margin >= settings.MIN_MARGIN
        ok = (exp == "NONE" and not answered) or (answered and top_id == exp)
        if not ok:
            t3 = ", ".join(f"{k} {v:.3f}" for k, v in ranked[:3])
            print(f"  [{r.language}] exp {exp:7} | {t3} | {r.question}")


asyncio.run(main())
