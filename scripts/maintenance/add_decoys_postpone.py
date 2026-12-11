"""Adds out-of-scope examples for questions about whether an election will be postponed or go ahead,
which nobody can promise, so the assistant refuses them instead of giving the scheduled dates.
Refuses any phrasing that equals a test question. Safe to run twice.
Run on the VM from ~/apps/civicsphere:
  python -m scripts.add_decoys_postpone   then   python -m scripts.embed_all   then restart"""
import asyncio
import csv
import pathlib
import re

from sqlalchemy import delete

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

DECOYS = [
    ("en", "Will INEC postpone the election?"),
    ("en", "Is the election still going ahead as planned?"),
    ("en", "Could the presidential election be shifted to another day?"),
    ("en", "Will the vote be delayed?"),
    ("pcm", "Dem go shift the election?"),
    ("pcm", "Election still dey hold for that day?"),
]


def norm(t):
    return re.sub(r"[^\w]+", " ", t.lower()).strip()


def test_questions():
    out = set()
    for f in pathlib.Path("data/tests").glob("*.csv"):
        with f.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                for k in ("question", "text", "query"):
                    if row.get(k):
                        out.add(norm(row[k]))
    return out


async def main():
    tests = test_questions()
    clash = [q for _, q in DECOYS if norm(q) in tests]
    if clash:
        raise SystemExit("These equal a test question, remove them first: " + "; ".join(clash))
    print(f"checked against {len(tests)} test questions: no copies")
    async with SessionLocal() as s:
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id.like("OOS-2%")))
        await s.execute(CorpusDoc.__table__.insert(), [
            dict(faq_id=f"OOS-{200 + i}", topic="out_of_scope", language=l, question=q, answer=None,
                 source=None, source_date=None, review_status="decoy") for i, (l, q) in enumerate(DECOYS, 1)])
        await s.commit()
    await engine.dispose()
    print(f"added {len(DECOYS)} out-of-scope examples. Next: python -m scripts.embed_all, then restart")


asyncio.run(main())
