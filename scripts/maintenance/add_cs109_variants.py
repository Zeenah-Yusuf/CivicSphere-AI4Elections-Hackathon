"""Adds short phrasings of the election-dates question (CS-109) so questions like
"when presidential election" are matched. Variants are used only for matching; the answer shown is
still the reviewed CS-109 text. Refuses any phrasing that equals a third-set test question.
Safe to run twice. Run on the VM from ~/apps/civicsphere:
  python -m scripts.add_cs109_variants   then   python -m scripts.embed_all   then restart"""
import asyncio
import csv
import pathlib
import re

from sqlalchemy import delete, select

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

VARIANTS = [
    ("en", "What day is the presidential election?"),
    ("en", "Presidential election 2027 date"),
    ("en", "When do we vote for president?"),
    ("en", "When is the governorship election?"),
    ("pcm", "When dem go do presidential election?"),
    ("pcm", "Which day be presidential election?"),
    ("ha", "Yaushe ne zaɓen shugaban ƙasa?"),
    ("yo", "Ìgbà wo ni ìdìbò Ààrẹ?"),
    ("ig", "Kedu mgbe ntuli aka onye isi ala?"),
]
FIRST = 5  # CS-109#v1 to v4 already exist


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
    clash = [q for _, q in VARIANTS if norm(q) in tests]
    if clash:
        raise SystemExit("These equal a test question, remove them first: " + "; ".join(clash))
    print(f"checked against {len(tests)} test questions: no copies")

    ids = [f"CS-109#v{FIRST + i}" for i in range(len(VARIANTS))]
    async with SessionLocal() as s:
        model = (await s.execute(select(CorpusDoc).where(CorpusDoc.faq_id == "CS-109#v1"))).scalars().first()
        if model is None:
            raise SystemExit("CS-109#v1 not found; nothing changed")
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id.in_(ids)))
        await s.execute(CorpusDoc.__table__.insert(), [
            dict(faq_id=i, topic=model.topic, language=l, question=q, answer=None,
                 source=model.source, source_date=model.source_date, review_status="variant")
            for i, (l, q) in zip(ids, VARIANTS)])
        await s.commit()
    await engine.dispose()
    print(f"added {len(VARIANTS)} CS-109 variants ({ids[0]} to {ids[-1]}). "
          "Next: python -m scripts.embed_all, then sudo systemctl restart civicsphere")


asyncio.run(main())
