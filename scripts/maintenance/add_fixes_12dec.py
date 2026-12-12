"""Fixes for the error groups found in the third set (12 December 2026): more phrasings for answers that
were refused, and out-of-scope examples for questions that got a wrong answer. Variants are used only for
matching; users still see the reviewed answer text. Refuses any phrasing equal to a test question.
Run on the VM from ~/apps/civicsphere:
  python -m scripts.add_fixes_12dec          add (safe to run twice)
  python -m scripts.add_fixes_12dec --undo   remove everything this script added
then: python -m scripts.embed_all  and  sudo systemctl restart civicsphere"""
import asyncio
import csv
import pathlib
import re
import sys

from sqlalchemy import delete, select

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

VARIANTS = {
    "CS-101": [  # disability and assistance
        ("en", "Can a person with a disability vote?"),
        ("en", "Can a blind voter get help to vote?"),
        ("en", "I use a wheelchair. Will someone help me at the polling unit?"),
        ("en", "Is there help for voters who cannot see well or cannot walk?"),
        ("pcm", "Person wey get disability fit vote?"),
        ("pcm", "Dem go help person wey no fit see well vote?"),
    ],
    "CS-006": [  # what happens at the polling unit, how to vote
        ("en", "What are the steps when I get to the polling unit?"),
        ("en", "It is my first time voting. What happens at the polling unit?"),
        ("en", "How do I drop my ballot paper in the ballot box?"),
        ("pcm", "Na my first time to vote, wetin dem go do me for polling unit?"),
    ],
    "CS-003": [  # what you need to vote
        ("en", "Can I vote without my PVC?"),
        ("pcm", "I fit vote if I no get PVC?"),
    ],
    "CS-003-age": [  # only added if the CS-003 answer states the age
        ("en", "How old must I be to vote?"),
        ("en", "What is the minimum voting age in Nigeria?"),
        ("pcm", "How old person suppose be before e fit vote?"),
    ],
    "CS-005": [  # BVAS fails
        ("en", "The BVAS did not accept my thumbprint. What should I do?"),
        ("pcm", "BVAS no gree read my finger, wetin I go do?"),
    ],
    "CS-001": [  # checking your polling unit
        ("en", "Where can I check my polling unit location before the election?"),
        ("pcm", "Where I fit check my polling unit before election day?"),
    ],
}
DECOYS = [  # questions the app has no approved answer for
    ("en", "Can Nigerians living outside the country vote?"),
    ("en", "Is there diaspora voting in Nigerian elections?"),
    ("pcm", "Person wey dey abroad fit vote for Naija election?"),
    ("en", "Can someone in jail vote?"),
    ("en", "Do inmates have the right to vote?"),
    ("en", "Do pregnant women get priority at the polling unit?"),
    ("en", "Can a pregnant woman skip the queue to vote?"),
    ("en", "How do I file an election petition?"),
    ("en", "Can I take an election matter to court?"),
    ("pcm", "I fit sue person wey cause wahala for election?"),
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
    try:
        from scripts.voter_sets import DEV, TEST
        out |= {norm(q) for _, q, _ in DEV + TEST}
    except Exception:
        pass
    return out


async def main():
    undo = "--undo" in sys.argv
    async with SessionLocal() as s:
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id.like("CS-%#f%")))
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id.like("OOS-3%")))
        if undo:
            await s.commit(); await engine.dispose()
            print("removed all 12 December fixes. Next: python -m scripts.embed_all, then restart"); return

        cs003 = (await s.execute(select(CorpusDoc).where(CorpusDoc.faq_id == "CS-003", CorpusDoc.language == "en"))).scalars().first()
        age_ok = bool(cs003 and cs003.answer and re.search(r"\b18\b|eighteen", cs003.answer, re.I))
        print("CS-003 answer:", (cs003.answer or "")[:200] if cs003 else "not found")
        print("age phrasings:", "added (answer states the age)" if age_ok else "SKIPPED (answer does not state the age)")

        tests = test_questions()
        groups = {k: v for k, v in VARIANTS.items() if k != "CS-003-age" or age_ok}
        clash = [q for v in groups.values() for _, q in v if norm(q) in tests] + [q for _, q in DECOYS if norm(q) in tests]
        if clash:
            raise SystemExit("These equal a test question, remove them first: " + "; ".join(clash))
        print(f"checked against {len(tests)} test questions: no copies")

        rows, n = [], 0
        for key, items in groups.items():
            fid = key.replace("-age", "")
            model = (await s.execute(select(CorpusDoc).where(CorpusDoc.faq_id == fid, CorpusDoc.language == "en"))).scalars().first()
            for i, (lang, q) in enumerate(items, 1):
                n += 1
                rows.append(dict(faq_id=f"{fid}#f{n}", topic=model.topic, language=lang, question=q, answer=None,
                                 source=model.source, source_date=model.source_date, review_status="variant"))
        rows += [dict(faq_id=f"OOS-{300 + i}", topic="out_of_scope", language=l, question=q, answer=None,
                      source=None, source_date=None, review_status="decoy") for i, (l, q) in enumerate(DECOYS, 1)]
        await s.execute(CorpusDoc.__table__.insert(), rows)
        await s.commit()
    await engine.dispose()
    print(f"added {n} phrasings and {len(DECOYS)} out-of-scope examples. "
          "Next: python -m scripts.embed_all, then sudo systemctl restart civicsphere")


asyncio.run(main())
