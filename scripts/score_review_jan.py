"""Scores the January 2027 held-out test questions ONCE (data/tests/review_jan.csv, never added to the corpus).
Usage:  python -m scripts.score_review_jan            (refuses to run a second time)
        python -m scripts.score_review_jan --force    (only if the first run failed part-way)
Writes data/tests/review_jan_results.csv. Uses the app's live settings (translate-first on or off as in .env)."""
import asyncio
import csv
import pathlib
import sys
from collections import defaultdict
from datetime import datetime

from app.core.config import settings
from app.dependencies.database import SessionLocal
from app.services import voter_service

SRC = pathlib.Path("data/tests/review_jan.csv")
OUT = pathlib.Path("data/tests/review_jan_results.csv")
MARK = pathlib.Path("data/tests/review_jan_SCORED.txt")


async def main():
    if MARK.exists() and "--force" not in sys.argv:
        sys.exit(f"Already scored ({MARK.read_text().strip()}). This set is scored once; see {OUT}")
    rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
    await voter_service.load_index()
    tally = defaultdict(lambda: defaultdict(int))
    out = []
    async with SessionLocal() as db:
        for r in rows:
            res = await voter_service.answer(db, r["question"], r["language"])
            exp, got = r["expected"].strip().upper(), res.get("source_id")
            answered = res["status"] == "answered"
            if exp == "REFUSE":
                o = "wrong" if answered else "correct"
            else:
                o = ("correct" if got == exp else "wrong") if answered else "refused"
            for k in (r["language"], "ALL"):
                tally[k][o] += 1
            out.append({**r, "status": res["status"], "got": got or "", "reason": res.get("abstain_reason") or "",
                        "score": res.get("score"), "outcome": o})
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    MARK.write_text(f"{datetime.now():%Y-%m-%d %H:%M}, translate-first {'on' if settings.TRANSLATE_ENABLED else 'off'}\n")
    print(f"{'lang':<5} correct refused wrong  total")
    for k in sorted(tally, key=lambda x: (x == "ALL", x)):
        t = tally[k]; n = t["correct"] + t["refused"] + t["wrong"]
        print(f"{k:<5} {t['correct']:>7} {t['refused']:>7} {t['wrong']:>5} {n:>6}   ({100 * t['correct'] / n:.0f}% correct)")
    print(f"details: {OUT}")


if __name__ == "__main__":
    asyncio.run(main())
