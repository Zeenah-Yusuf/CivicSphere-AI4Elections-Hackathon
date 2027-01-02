"""2 January 2027 fix: questions about what a PVC costs were matched to CS-107 (where to collect a PVC).
There is no approved answer on fees yet, so these examples teach the app to refuse them. Safe to run twice.
Checks that none of them equals a test question.
Run from the project root:  python -m scripts.maintenance.add_fixes_2jan   (--undo removes them)
then: python -m scripts.embed_all  and restart the app"""
import asyncio
import csv
import pathlib
import re
import sys

from sqlalchemy import delete

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

DECOYS = [
    ("en", "Do I pay for my PVC?"),
    ("en", "Is the PVC free?"),
    ("en", "How much money do I pay for a voter's card?"),
    ("pcm", "Dem dey collect money for PVC?"),
    ("pcm", "PVC na free or I go pay?"),
]


def norm(t):
    return re.sub(r"[^\w]+", " ", t.lower()).strip()


async def main():
    tests = set()
    for f in pathlib.Path("data/tests").glob("*.csv"):
        with f.open(encoding="utf-8") as fh:
            tests |= {norm(r["question"]) for r in csv.DictReader(fh) if r.get("question")}
    from scripts.voter_sets import DEV, TEST
    tests |= {norm(q) for _, q, _ in DEV + TEST}
    clash = [q for _, q in DECOYS if norm(q) in tests]
    if clash:
        sys.exit("equal to a test question: " + "; ".join(clash))
    async with SessionLocal() as s:
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id.like("OOS-4%")))
        if "--undo" not in sys.argv:
            await s.execute(CorpusDoc.__table__.insert(), [
                dict(faq_id=f"OOS-{400 + i}", topic="out_of_scope", language=l, question=q, answer=None,
                     source=None, source_date=None, review_status="decoy") for i, (l, q) in enumerate(DECOYS, 1)])
        await s.commit()
    await engine.dispose()
    print("removed" if "--undo" in sys.argv else f"added {len(DECOYS)} out-of-scope examples (PVC fees)",
          "- next: python -m scripts.embed_all, then restart")


asyncio.run(main())
