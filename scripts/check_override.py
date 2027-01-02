"""Shows, for sample questions and reports, whether the app answers or sends the person to the Report screen.
Usage: python -m scripts.check_override   (runs in-process, no server needed)
Rule questions should say ANSWER; incident reports should say REPORT."""
import asyncio

from app.core.config import settings
from app.dependencies.database import SessionLocal
from app.pipeline.router import looks_like_question
from app.pipeline.router import route
from app.services import voter_service

SAMPLES = [
    ("rule", "en", "Is vote buying legal?"),
    ("rule", "en", "Can I still vote if I am on the queue at 2:30pm?"),
    ("rule", "en", "Do pregnant women join a separate queue?"),
    ("rule", "pcm", "Dem fit jail person wey buy vote?"),
    ("report", "en", "There is a long queue at my polling unit"),
    ("report", "en", "People are buying votes at my polling unit right now"),
    ("report", "en", "The queue is not moving and officials have not arrived"),
    ("report", "pcm", "Dem dey buy vote for my area now now"),
    ("report", "en", "Thugs are threatening voters on the queue"),
    ("report", "pcm", "Dem dey share money make we vote their party"),
    ("rule", "en", "what happens if someone pays me to vote"),
]


async def main():
    await voter_service.load_index()
    topics = {t.strip() for t in settings.REPORT_OVERRIDE_TOPICS.split(",")}
    async with SessionLocal() as db:
        for kind, lang, q in SAMPLES:
            if route(q) != "observe":
                print(f"{kind:<6} not a report route      {q}"); continue
            r = await voter_service.answer(db, q, lang)
            ok = looks_like_question(q) and r["status"] == "answered" and r.get("source_id") in topics and (r.get("score") or 0) >= settings.REPORT_OVERRIDE_SCORE
            print(f"{kind:<6} {'ANSWER' if ok else 'REPORT':<6} {r.get('source_id') or '-':<7} score {r.get('score')}  {q}")
    print(f"threshold REPORT_OVERRIDE_SCORE = {settings.REPORT_OVERRIDE_SCORE}")


if __name__ == "__main__":
    asyncio.run(main())
