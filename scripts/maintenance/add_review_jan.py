"""Adds the final review round (January 2027) to the corpus:
  - 10 new approved answers (CS-110 to CS-119) in English, Hausa, Yoruba, Igbo and Nigerian Pidgin,
    written by Precious Kulutuye from the Electoral Act 2026 and INEC's Regulations and Guidelines for the
    Conduct of Elections 2026, translated and signed off by the native-speaker reviewers;
  - ways of asking written by the reviewers the way voters type (Hausa, Yoruba, Igbo, Pidgin), used only for matching;
  - removes old out-of-scope examples that these new answers now cover (voting hours, voting abroad,
    priority queue), so those questions are answered instead of refused.
Refuses to add any phrasing that equals a test question. Content: data/review_jan_corpus.json.
Run from the project root:
  python -m scripts.maintenance.add_review_jan          add (safe to run twice)
  python -m scripts.maintenance.add_review_jan --undo   remove what this script added (removed decoys are NOT restored;
                                                        rerun scripts/maintenance/add_decoys*.py for that)
then: python -m scripts.embed_all  and restart the app"""
import asyncio
import csv
import json
import pathlib
import re
import sys

from sqlalchemy import delete, or_

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

DATA = pathlib.Path("data/review_jan_corpus.json")
NEW_IDS = [f"CS-{n}" for n in range(110, 120)]
COVERED_DECOYS = [  # old "refuse" examples whose topic now has an approved answer
    "Can Nigerians living abroad vote?",                       # CS-115
    "Can Nigerians living outside the country vote?",          # CS-115
    "Is there diaspora voting in Nigerian elections?",         # CS-115
    "Person wey dey abroad fit vote for Naija election?",      # CS-115
    "Do pregnant women get priority at the polling unit?",     # CS-114
    "Can a pregnant woman skip the queue to vote?",            # CS-114
    "What are the voting hours on election day?",              # CS-110
    "At what time does voting close?",                         # CS-110
    "When do they start accreditation in the morning?",        # CS-110
    "What time dem dey open polling unit?",                    # CS-110
]


def norm(t):
    return re.sub(r"[^\w]+", " ", t.lower()).strip()


def test_questions():
    out = set()
    for f in pathlib.Path("data/tests").glob("*.csv"):
        with f.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row.get("question"):
                    out.add(norm(row["question"]))
    try:
        from scripts.voter_sets import DEV, TEST
        out |= {norm(q) for _, q, _ in DEV + TEST}
    except Exception:
        pass
    return out


async def main():
    undo = "--undo" in sys.argv
    data = json.loads(DATA.read_text(encoding="utf-8"))
    async with SessionLocal() as s:
        await s.execute(delete(CorpusDoc).where(or_(CorpusDoc.faq_id.in_(NEW_IDS), CorpusDoc.faq_id.like("CS-%#r%"))))
        if undo:
            await s.commit(); await engine.dispose()
            print("removed CS-110 to CS-119 and the January phrasings. Next: python -m scripts.embed_all, then restart")
            return

        tests = test_questions()
        if not pathlib.Path("data/tests/review_jan.csv").exists():
            raise SystemExit("data/tests/review_jan.csv is missing: copy it in first, so phrasings are checked against it")
        clash = [v["question"] for v in data["variants"] if norm(v["question"]) in tests]
        if clash:
            raise SystemExit("These equal a test question, remove them first: " + "; ".join(clash))
        print(f"checked {len(data['variants'])} phrasings against {len(tests)} test questions: no copies")

        gone = (await s.execute(delete(CorpusDoc).where(CorpusDoc.review_status == "decoy",
                                                        CorpusDoc.question.in_(COVERED_DECOYS)))).rowcount
        rows = [dict(faq_id=a["faq_id"], topic=a["topic"], language=a["language"], question=a["question"],
                     answer=a["answer"], source=a["source"], source_date=a["source_date"], review_status="approved")
                for a in data["answers"]]
        topic = {a["faq_id"]: a["topic"] for a in data["answers"]}
        seen, n = set(), 0
        for v in data["variants"]:
            key = (v["faq_id"], v["language"], norm(v["question"]))
            if key in seen:
                continue
            seen.add(key); n += 1
            rows.append(dict(faq_id=f"{v['faq_id']}#r{n}", topic=topic.get(v["faq_id"], "variant"),
                             language=v["language"], question=v["question"], answer=None, source=None,
                             source_date=None, review_status="variant"))
        await s.execute(CorpusDoc.__table__.insert(), rows)
        await s.commit()
    await engine.dispose()
    print(f"added {len(data['answers'])} approved answers, {n} phrasings; removed {gone} covered out-of-scope examples.")
    print("Next: python -m scripts.embed_all, then restart the app")


asyncio.run(main())
