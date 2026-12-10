"""Adds out-of-scope examples so the assistant refuses questions it has no approved answer for
(voting hours until INEC's notice of poll, and who holds INEC offices). Safe to run twice.
Run from the backend folder:  python -m scripts.add_decoys   then   python -m scripts.embed_all"""
import asyncio

from sqlalchemy import delete

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

DECOYS = [
    ("en", "What are the voting hours on election day?"),
    ("en", "At what time does voting close?"),
    ("en", "When do they start accreditation in the morning?"),
    ("pcm", "What time dem dey open polling unit?"),
    ("en", "Who heads INEC?"),
    ("en", "Who is the chairman of the electoral commission?"),
    ("en", "Who is the Resident Electoral Commissioner in my state?"),
    ("pcm", "Who be INEC oga?"),
]


async def main():
    async with SessionLocal() as s:
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id.like("OOS-1%")))
        await s.execute(CorpusDoc.__table__.insert(), [
            dict(faq_id=f"OOS-{100 + i}", topic="out_of_scope", language=l, question=q, answer=None,
                 source=None, source_date=None, review_status="decoy") for i, (l, q) in enumerate(DECOYS, 1)])
        await s.commit()
    await engine.dispose()
    print(f"added {len(DECOYS)} out-of-scope examples. Next: python -m scripts.embed_all, then restart")


asyncio.run(main())
