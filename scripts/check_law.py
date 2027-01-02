"""Shows the sections "Look up the law" returns for sample questions, with scores, to set LAW_MIN_SCORE.
Usage: python -m scripts.check_law        (in-process; no server needed)
The first 10 questions should find the section named; the last 4 are off-topic and should find nothing."""
import asyncio

from app.core.config import settings
from app.services import law_service

SAMPLES = [
    ("en", "What is the punishment for vote buying?", 22),
    ("en", "Can someone help a blind voter in the voting cubicle?", 54),
    ("en", "What happens at the close of poll?", 59),
    ("en", "Is campaigning allowed near a polling unit on election day?", 130),
    ("en", "How are election results announced and who declares the winner?", 25),
    ("en", "How do I replace a lost voter's card?", 18),
    ("en", "Who can register to vote?", 12),
    ("en", "How long before an election does INEC publish the notice of poll?", 44),
    ("pcm", "Wetin go happen to person wey snatch ballot box?", 130),
    ("ha", "Menene hukuncin sayen kuri'a?", 22),
    ("en", "What is the weather in Lagos today?", None),
    ("en", "Tell me a joke", None),
    ("en", "Who is the best footballer in Nigeria?", None),
    ("en", "How do I cook jollof rice?", None),
]


async def main():
    await law_service.load_index()
    if law_service._index["matrix"] is None:
        raise SystemExit("The law is not loaded yet: run python -m scripts.load_law first")
    for lang, q, want in SAMPLES:
        r = await law_service.search(q, lang)
        got = [x["section"] for x in r["results"]]
        ok = (want in got) if want else not got
        print(f"{'OK ' if ok else 'MISS'} want {str(want):<5} got {str(got):<14} top {r.get('top_score')}  {q}")
    print(f"LAW_MIN_SCORE = {settings.LAW_MIN_SCORE}  (raise it if off-topic questions find sections;"
          " lower it if real questions find nothing)")


if __name__ == "__main__":
    asyncio.run(main())
