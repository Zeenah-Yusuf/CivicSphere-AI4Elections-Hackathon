"""Loads the returned review workbooks back into the database.
python -m scripts.import_review review/Habibat_returned.xlsx review/Precious_returned.xlsx
Only rows with a valid verdict AND a reviewer name are accepted. Then run: python -m scripts.embed_all"""
import asyncio
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
from sqlalchemy import delete, select, update

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

stats: Counter = Counter()
tests: list[dict] = []


def sheet(xl: pd.ExcelFile, name: str) -> list[dict]:
    return pd.read_excel(xl, sheet_name=name, dtype=str).fillna("").to_dict("records") if name in xl.sheet_names else []


def src_text(r: dict) -> str:
    parts = [r["official_source_title"].strip(), f"({r['edition_or_year'].strip()})" if r["edition_or_year"].strip() else "",
             r["official_source_link"].strip(), f"accessed {r['date_accessed'].strip()}" if r["date_accessed"].strip() else ""]
    return " ".join(p for p in parts if p)


def collect_tests(rows: list[dict]) -> None:
    for r in rows:
        q, exp = r["question"].strip(), r["expected_faq_id_or_REFUSE"].strip()
        if q and exp:
            tests.append(dict(writer=r["writer"], language=r["language"], question=q, expected=exp, typo_or_short=r["typo_or_very_short"]))
        elif q:
            stats["tests_skipped_no_label"] += 1


async def habibat(s, xl: pd.ExcelFile) -> None:
    for r in sheet(xl, "1 Translations"):
        v, who = r["verdict"].strip(), r["reviewer_name"].strip()
        if not v:
            continue
        if v not in ("Correct", "Fix", "Reject") or not who:
            stats["translation_rows_skipped (need verdict + reviewer name)"] += 1
            continue
        cond = (CorpusDoc.faq_id == r["faq_id"], CorpusDoc.language == r["language"])
        vals: dict = {"review_status": "rejected" if v == "Reject" else "approved"}
        cq, ca = r["corrected_question"].strip(), r["corrected_answer"].strip()
        if v == "Fix":
            if not (cq or ca):
                stats["translation_fix_without_text"] += 1
                continue
            if cq:
                vals.update(question=cq, embedding=None)
            if ca:
                vals["answer"] = ca
        res = await s.execute(update(CorpusDoc).where(*cond).values(**vals))
        stats[f"translation_{v}"] += res.rowcount

    for r in sheet(xl, "3 Paraphrases"):
        q = r["your_paraphrase"].strip()
        if not q:
            continue
        fid = f"{r['faq_id']}#h{r['language']}{r['slot']}"
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id == fid))
        await s.execute(CorpusDoc.__table__.insert(), [dict(
            faq_id=fid, topic="variant", language=r["language"], question=q, answer=None, source=None,
            source_date=None, review_status="variant")])
        stats["paraphrases_added"] += 1

    msgs = []
    for r in sheet(xl, "2 System messages"):
        v, who = r["verdict"].strip(), r["reviewer_name"].strip()
        text = r["corrected_or_new_text"].strip() or (r["current_text"].strip() if v == "Correct" else "")
        if v in ("Correct", "Fix", "New") and who and text:
            msgs.append(dict(key=r["key"], language=r["language"], text=text, reviewed_by=who))
    if msgs:
        Path("data").mkdir(exist_ok=True)
        Path("data/ui_messages.json").write_text(json.dumps(msgs, ensure_ascii=False, indent=1), encoding="utf-8")
        stats["system_messages_saved"] += len(msgs)

    collect_tests(sheet(xl, "4 Test questions"))


async def precious(s, xl: pd.ExcelFile) -> None:
    for r in sheet(xl, "1 Source check"):
        v, who = r["verdict"].strip(), r["reviewer_name"].strip()
        if not v:
            continue
        if v not in ("Verified", "Corrected", "Remove") or not who:
            stats["source_rows_skipped (need verdict + reviewer name)"] += 1
            continue
        fid, src = r["faq_id"], src_text(r)
        en = (CorpusDoc.faq_id == fid, CorpusDoc.language == "en")
        if v == "Remove":
            await s.execute(update(CorpusDoc).where(CorpusDoc.faq_id == fid).values(review_status="rejected"))
            stats["entries_removed"] += 1
            continue
        vals: dict = {"review_status": "approved"}
        if src:
            vals["source"] = src
        if r["date_accessed"].strip():
            vals["source_date"] = r["date_accessed"].strip()
        if v == "Corrected":
            if not r["corrected_answer"].strip():
                stats["corrections_without_text"] += 1
                continue
            vals["answer"] = r["corrected_answer"].strip()
            reset = await s.execute(update(CorpusDoc).where(
                CorpusDoc.faq_id == fid, CorpusDoc.language != "en").values(review_status="draft_needs_review"))
            stats["translations_reset_to_draft (re-review needed)"] += reset.rowcount
        await s.execute(update(CorpusDoc).where(*en).values(**vals))
        stats[f"english_{v}"] += 1

    ids = (await s.execute(select(CorpusDoc.faq_id).where(CorpusDoc.faq_id.like("CS-%")))).scalars().all()
    nxt = max([int(m.group(1)) for i in ids if (m := re.fullmatch(r"CS-(\d+)", i))] or [0]) + 1
    for r in sheet(xl, "2 Content gaps"):
        if r["status"].strip() != "Drafted":
            continue
        q, a, src = r["proposed_question"].strip(), r["proposed_answer"].strip(), src_text(r)
        if not (q and a and r["official_source_link"].strip()):
            stats["gap_rows_skipped (need question, answer and source link)"] += 1
            continue
        await s.execute(CorpusDoc.__table__.insert(), [dict(
            faq_id=f"CS-{nxt:03d}", topic=r["gap_id"].lower(), language="en", question=q, answer=a, source=src,
            source_date=r["date_accessed"].strip() or None, review_status="approved")])
        nxt += 1
        stats["new_entries_added"] += 1

    collect_tests(sheet(xl, "4 Test questions"))


async def main(paths: list[str]) -> None:
    async with SessionLocal() as s:
        for p in paths:
            xl = pd.ExcelFile(p)
            await (habibat if "1 Translations" in xl.sheet_names else precious)(s, xl)
        await s.commit()
    await engine.dispose()
    if tests:
        Path("data/tests").mkdir(parents=True, exist_ok=True)
        pd.DataFrame(tests).to_csv("data/tests/third_set.csv", index=False, encoding="utf-8")
        stats["third_set_questions"] = len(tests)
    for k, v in sorted(stats.items()):
        print(f"{k}: {v}")
    print("\nNext: python -m scripts.embed_all, restart the server, rerun the evals.")


asyncio.run(main(sys.argv[1:]))
