"""Shows why a question about election dates is refused. Changes nothing.
Run on the VM from ~/apps/civicsphere:  python -m scripts.check_cs109"""
import asyncio
import json
import urllib.request

from sqlalchemy import select

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

QUESTIONS = ["when presidential election", "When is the presidential election?",
             "presidential election date", "When is the 2027 election?"]


async def main():
    async with SessionLocal() as s:
        rows = (await s.execute(select(CorpusDoc).where(CorpusDoc.faq_id.like("CS-109%"))
                                .order_by(CorpusDoc.faq_id, CorpusDoc.language))).scalars().all()
        print(f"{len(rows)} CS-109 rows")
        for r in rows:
            print(f"  {r.faq_id:10} {r.language:4} {r.review_status:20} answer={'yes' if r.answer else 'no '} | {r.question}")
        one = (await s.execute(select(CorpusDoc).where(CorpusDoc.faq_id.like("CS-001v%")).limit(1))).scalars().first()
        if one:
            print(f"example variant: {one.faq_id} {one.language} status={one.review_status} "
                  f"answer={'yes' if one.answer else 'no'} source={'yes' if one.source else 'no'}")
    await engine.dispose()
    for q in QUESTIONS:
        req = urllib.request.Request("http://127.0.0.1:8000/v1/ask", method="POST",
                                     data=json.dumps({"text": q, "language": "en"}).encode(),
                                     headers={"Content-Type": "application/json"})
        r = json.loads(urllib.request.urlopen(req, timeout=60).read())
        keep = {k: r.get(k) for k in ("status", "faq_id", "score", "margin", "reason", "top", "candidates", "debug") if k in r}
        print(f"\n{q!r}\n  {json.dumps(keep, ensure_ascii=False)[:400]}")


asyncio.run(main())
