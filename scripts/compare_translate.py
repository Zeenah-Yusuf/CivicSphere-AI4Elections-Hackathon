"""Compares answers with translate-first matching OFF and ON, question by question.
Usage:  python -m scripts.compare_translate [dev] [test] [third]      (default: all three)
Needs AZURE_TRANSLATOR_KEY in .env; TRANSLATE_ENABLED can stay false, this script turns it on for the ON run only.
Runs in-process (no server needed). Nothing is changed in the database except the usual audit-free reads.
Keep translate-first only if ON gives fewer refusals AND no more wrong answers than OFF."""
import asyncio
import sys
from collections import defaultdict
from pathlib import Path

from app.core.config import settings
from app.dependencies.database import SessionLocal
from app.services import voter_service
from scripts.voter_sets import DEV, TEST


def load_sets(names: list[str]) -> dict[str, list[tuple[str, str, str]]]:
    sets = {}
    if "dev" in names:
        sets["dev"] = DEV
    if "test" in names:
        sets["test"] = TEST
    if "third" in names and Path("data/tests/third_set.csv").exists():
        import pandas as pd
        df = pd.read_csv("data/tests/third_set.csv").fillna("")
        sets["third"] = [(r.language, r.question,
                          "NONE" if r.expected.strip().upper() == "REFUSE" else r.expected.strip())
                         for r in df.itertuples()]
    return sets


def outcome(res: dict, expected: str) -> str:
    answered = res["status"] == "answered"
    if expected == "NONE":
        return "wrong" if answered else "correct"
    if answered:
        return "correct" if res["source_id"] == expected else "wrong"
    return "refused"


async def main() -> None:
    if not settings.AZURE_TRANSLATOR_KEY:
        sys.exit("AZURE_TRANSLATOR_KEY is not set in .env")
    names = sys.argv[1:] or ["dev", "test", "third"]
    sets = load_sets(names)
    await voter_service.load_index()
    async with SessionLocal() as db:
        for name, items in sets.items():
            tally = {m: defaultdict(lambda: defaultdict(int)) for m in ("off", "on")}
            changed = []
            for lang, q, exp in items:
                off = outcome(await voter_service.answer(db, q, lang, translate=False), exp)
                on = outcome(await voter_service.answer(db, q, lang, translate=True), exp)
                for m, o in (("off", off), ("on", on)):
                    tally[m][lang][o] += 1
                    tally[m]["ALL"][o] += 1
                if off != on:
                    changed.append((lang, off, on, q, exp))
            print(f"\n== {name}: {len(items)} questions")
            print(f"{'lang':<5} {'OFF correct/refused/wrong':<28} {'ON correct/refused/wrong'}")
            for lang in sorted(tally["off"], key=lambda x: (x == "ALL", x)):
                f = lambda m: f"{tally[m][lang]['correct']}/{tally[m][lang]['refused']}/{tally[m][lang]['wrong']}"
                print(f"{lang:<5} {f('off'):<28} {f('on')}")
            for lang, off, on, q, exp in changed:
                print(f"  [{lang}] {off} -> {on}  expected {exp}: {q}")
            wrong_off, wrong_on = tally["off"]["ALL"]["wrong"], tally["on"]["ALL"]["wrong"]
            verdict = "KEEP (fewer refusals, no extra wrong answers)" if (
                tally["on"]["ALL"]["correct"] > tally["off"]["ALL"]["correct"] and wrong_on <= wrong_off) else "DO NOT KEEP"
            print(f"  verdict for {name}: {verdict}")


if __name__ == "__main__":
    asyncio.run(main())
