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

# Options: --tests-only (only extract test questions, never touch the database)
#          --langs=ha,yo (only accept translation rows and paraphrases in these languages)
ARGS = sys.argv[1:]
TESTS_ONLY = "--tests-only" in ARGS
LANGS = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--langs=")), None)
NEW_VARIANTS = {  # retrieval variants for entries created from content gaps (written from the answer text)
    "CS-101": [("en", "Does the polling unit provide assistance for voters with disabilities?"),
               ("en", "Can someone with a disability bring a helper into the voting compartment?"),
               ("en", "Are Braille, sign language or large print aids provided to voters?"),
               ("pcm", "Person wey get disability fit get help to vote?")],
    "CS-104": [("en", "What are the official voting hours?"), ("en", "How long does voting last on election day?"),
               ("en", "Is there a cut-off time for joining the queue to vote?"),
               ("pcm", "Wetin be the time dem de start and finish voting?")],
    "CS-106": [("en", "Which official declares the presidential winner?"), ("en", "Where are election results collated and announced?"),
               ("en", "At what levels are election results collated?"), ("pcm", "Na who dey declare who win the election?")],
}
HOLD = set(next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--hold=")), []))
PLACEHOLDERS = {"new text", "text", "tbd", "todo", "xxx", "n/a", "corrected", "correct", "fixed", "done", "yes", "ok"}


def clean_text(value: str) -> str:
    """Removes spreadsheet artefacts: literal backslash-n sequences, stray surrounding quotes, extra spaces."""
    v = (value or "").replace("\\n", " ").replace("\r", " ").replace("\n", " ")
    v = " ".join(v.split())
    return v.strip(" '\"\u2018\u2019\u201c\u201d`")


def sheet(xl: pd.ExcelFile, name: str) -> list[dict]:
    return pd.read_excel(xl, sheet_name=name, dtype=str).fillna("").to_dict("records") if name in xl.sheet_names else []


def src_text(r: dict) -> str:
    parts = [r["official_source_title"].strip(), f"({r['edition_or_year'].strip()})" if r["edition_or_year"].strip() else "",
             r["official_source_link"].strip(), f"accessed {r['date_accessed'].strip()}" if r["date_accessed"].strip() else ""]
    return " ".join(p for p in parts if p)


def collect_tests(rows: list[dict]) -> None:
    for r in rows:
        q, exp = clean_text(r["question"]), r["expected_faq_id_or_REFUSE"].strip()
        if q and exp:
            tests.append(dict(writer=r["writer"], language=r["language"], question=q, expected=exp, typo_or_short=r["typo_or_very_short"]))
        elif q:
            stats["tests_skipped_no_label"] += 1


async def habibat(s, xl: pd.ExcelFile) -> None:
    if TESTS_ONLY:
        collect_tests(sheet(xl, "4 Test questions"))
        return
    for r in sheet(xl, "1 Translations"):
        v, who = r["verdict"].strip(), r["reviewer_name"].strip()
        if not v:
            continue
        if LANGS and r["language"] not in LANGS:
            stats[f"translation_rows_skipped_language_{r['language']} (not in --langs)"] += 1
            continue
        if v not in ("Correct", "Fix", "Reject") or not who:
            stats["translation_rows_skipped (need verdict + reviewer name)"] += 1
            continue
        cond = (CorpusDoc.faq_id == r["faq_id"], CorpusDoc.language == r["language"])
        vals: dict = {"review_status": "rejected" if v == "Reject" else "approved"}
        cq, ca = clean_text(r["corrected_question"]), clean_text(r["corrected_answer"])
        if cq.lower() in PLACEHOLDERS:
            cq = ""
        if ca.lower() in PLACEHOLDERS:
            ca = ""
        if v == "Fix":
            if not (cq or ca):
                stats["translation_fix_SKIPPED_no_real_corrected_text (cells hold a placeholder or are empty)"] += 1
                continue
            if cq:
                vals.update(question=cq, embedding=None)
            if ca:
                vals["answer"] = ca
        res = await s.execute(update(CorpusDoc).where(*cond).values(**vals))
        stats[f"translation_{v}"] += res.rowcount

    for r in sheet(xl, "3 Paraphrases"):
        q = clean_text(r["your_paraphrase"])
        if not q:
            continue
        if (LANGS and r["language"] not in LANGS) or len(q) < 12 or q.lower() in PLACEHOLDERS:
            stats["paraphrases_skipped (language filter, too short or placeholder)"] += 1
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
        text = clean_text(r["corrected_or_new_text"]) or (clean_text(r["current_text"]) if v == "Correct" else "")
        if text.strip().lower() in PLACEHOLDERS:
            stats["system_messages_skipped_PLACEHOLDER_TEXT (needs a real translation)"] += 1
            continue
        if LANGS and r["language"] not in LANGS:
            continue
        if v in ("Correct", "Fix", "New") and who and text:
            msgs.append(dict(key=r["key"], language=r["language"], text=text, reviewed_by=who))
    if msgs:
        Path("data").mkdir(exist_ok=True)
        Path("data/ui_messages.json").write_text(json.dumps(msgs, ensure_ascii=False, indent=1), encoding="utf-8")
        stats["system_messages_saved"] += len(msgs)

    collect_tests(sheet(xl, "4 Test questions"))


async def precious(s, xl: pd.ExcelFile) -> None:
    if TESTS_ONLY:
        collect_tests(sheet(xl, "4 Test questions"))
        return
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
        if not (r["official_source_link"].strip() and r["date_accessed"].strip()):
            stats["source_rows_skipped (Verified/Corrected needs a source link and a date accessed)"] += 1
            continue
        vals: dict = {"review_status": "approved", "source": src, "source_date": r["date_accessed"].strip()}
        if v == "Corrected":
            ca = clean_text(r["corrected_answer"])
            if not ca or ca.lower() in PLACEHOLDERS:
                stats["corrections_without_real_text"] += 1
                continue
            vals["answer"] = ca
            reset = await s.execute(update(CorpusDoc).where(
                CorpusDoc.faq_id == fid, CorpusDoc.language != "en").values(review_status="draft_needs_review"))
            stats["translations_reset_to_draft (re-review needed)"] += reset.rowcount
        await s.execute(update(CorpusDoc).where(*en).values(**vals))
        stats[f"english_{v}"] += 1

    for r in sheet(xl, "2 Content gaps"):
        gid = r["gap_id"].strip()
        if r["status"].strip() not in ("Drafted", "Found source"):
            continue
        if gid in HOLD:
            stats[f"gap_held_by_option ({gid})"] += 1
            continue
        q, a, src = clean_text(r["proposed_question"]), clean_text(r["proposed_answer"]), src_text(r)
        m = re.search(r"\d+", gid)
        if not (q and a and r["official_source_link"].strip() and m):
            stats["gap_rows_skipped (need question, answer and source link)"] += 1
            continue
        q = q[:1].upper() + q[1:]
        fid = f"CS-{100 + int(m.group())}"
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id == fid))
        await s.execute(delete(CorpusDoc).where(CorpusDoc.faq_id.like(f"{fid}#v%")))
        await s.execute(CorpusDoc.__table__.insert(), [dict(
            faq_id=fid, topic=gid.lower(), language="en", question=q, answer=a, source=src,
            source_date=r["date_accessed"].strip() or None, review_status="approved")])
        for n, (lang, vq) in enumerate(NEW_VARIANTS.get(fid, []), 1):
            await s.execute(CorpusDoc.__table__.insert(), [dict(
                faq_id=f"{fid}#v{n}", topic="variant", language=lang, question=vq, answer=None, source=None,
                source_date=None, review_status="variant")])
        stats[f"new_entry {fid} from {gid}"] += 1

    collect_tests(sheet(xl, "4 Test questions"))


async def main(paths: list[str]) -> None:
    paths = [p for p in paths if not p.startswith("--")]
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
    if TESTS_ONLY:
        print("\n--tests-only: the database was NOT changed.")
    else:
        print("\nNext: python -m scripts.embed_all, restart the server, rerun the evals.")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
