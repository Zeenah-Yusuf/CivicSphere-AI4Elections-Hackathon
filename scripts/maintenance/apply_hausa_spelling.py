"""Applies Habibat's documented Hausa spelling corrections to the Hausa corpus rows and marks them approved.
Her notes on every Hausa row say: "zabe" -> "zaɓe" and "kuri'a" -> "ƙuri'a".
Writes review/hausa_final.txt so she can confirm the final text. Then run: python -m scripts.embed_all
(If she disagrees with anything, edit the text in the database or in scripts/load_corpus.py, do not re-run load_corpus first.)"""
import asyncio
from pathlib import Path

from sqlalchemy import select

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc

RULES = [("zabe", "zaɓe"), ("Zabe", "Zaɓe"), ("kuri'a", "ƙuri'a"), ("Kuri'a", "Ƙuri'a")]


def fix(text: str | None) -> str | None:
    if text is None:
        return None
    for a, b in RULES:
        text = text.replace(a, b)
    return text


async def main():
    async with SessionLocal() as s:
        rows = (await s.execute(select(CorpusDoc).where(
            CorpusDoc.language == "ha", CorpusDoc.answer.is_not(None)).order_by(CorpusDoc.faq_id))).scalars().all()
        lines = []
        for r in rows:
            r.question, r.answer = fix(r.question), fix(r.answer)
            r.review_status, r.embedding = "approved", None
            lines.append(f"{r.faq_id}\nQ: {r.question}\nA: {r.answer}\n")
        await s.commit()
    Path("review").mkdir(exist_ok=True)
    Path("review/hausa_final.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"Updated {len(rows)} Hausa entries. Send review/hausa_final.txt to Habibat to confirm.")
    print("Next: python -m scripts.embed_all")
    await engine.dispose()


asyncio.run(main())
