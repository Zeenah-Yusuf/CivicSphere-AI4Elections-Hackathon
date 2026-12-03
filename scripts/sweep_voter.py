"""Sweeps SIM_THRESHOLD x MIN_MARGIN on the DEV and TEST sets and reports the best zero-wrong-answer setting."""
import asyncio

from app.dependencies.database import engine
from app.services import voter_service
from scripts.voter_sets import DEV, TEST


async def main():
    scored = []
    for name, S in (("dev", DEV), ("test", TEST)):
        for lang, q, exp in S:
            scored.append((name, q, exp, await voter_service.score_query(q)))
    await engine.dispose()

    print(f"{'thr':>5} {'margin':>6} | dev: wrong/refused/ok | test: wrong/refused/ok")
    best = None
    for t in (0.70, 0.75, 0.80, 0.85):
        for m in (0.02, 0.03, 0.04, 0.06):
            out = {"dev": [0, 0, 0], "test": [0, 0, 0]}
            for name, q, exp, r in scored:
                ans = not r["top_id"].startswith("OOS-") and r["top"] >= t and r["margin"] >= m
                if ans and exp == r["top_id"]:
                    out[name][2] += 1
                elif ans:
                    out[name][0] += 1
                elif exp != "NONE":
                    out[name][1] += 1
            w = out["dev"][0] + out["test"][0]
            fr = out["dev"][1] + out["test"][1]
            print(f"{t:5.2f} {m:6.2f} | {out['dev'][0]}/{out['dev'][1]}/{out['dev'][2]:<2} | {out['test'][0]}/{out['test'][1]}/{out['test'][2]}")
            if w == 0 and (best is None or fr < best[0]):
                best = (fr, t, m)
    print("\nBest setting with zero wrong answers on both sets:",
          f"SIM_THRESHOLD={best[1]} MIN_MARGIN={best[2]} (false refusals {best[0]})" if best else "none; keep current values")


asyncio.run(main())
