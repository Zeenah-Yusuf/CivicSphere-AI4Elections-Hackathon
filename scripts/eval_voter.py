"""Usage: python -m scripts.eval_voter dev|test|third   (server must be running)
'third' scores data/tests/third_set.csv (questions written by Precious and Habibat). Run it ONCE, no tuning afterwards."""
import sys

import httpx

from scripts.voter_sets import DEV, TEST

name = sys.argv[1] if len(sys.argv) > 1 else "test"
if name == "third":
    import pandas as pd
    df = pd.read_csv("data/tests/third_set.csv").fillna("")
    SET = [(r.language, r.question, "NONE" if r.expected.strip().upper() == "REFUSE" else r.expected.strip()) for r in df.itertuples()]
else:
    SET = TEST if name == "test" else DEV

correct = fn = wrong_ans = refused_ok = wrongly_answered = 0
fails = []
with httpx.Client(timeout=60) as c:
    try:
        ok = c.get("http://127.0.0.1:8000/v1/health").status_code == 200
    except httpx.HTTPError:
        ok = False
    if not ok:
        sys.exit("The API is not ready yet (it needs about 2.5 minutes after a restart). Try again shortly.")
    for lang, q, exp in SET:
        r = c.post("http://127.0.0.1:8000/v1/ask", json={"text": q, "language": lang}).json()
        answered = r["status"] == "answered"
        if exp == "NONE":
            if answered:
                wrongly_answered += 1
                fails.append(("WRONG-ANSWER (should refuse)", lang, q, r["source_id"], r["score"], r["margin"]))
            else:
                refused_ok += 1
        elif answered and r["source_id"] == exp:
            correct += 1
        elif answered:
            wrong_ans += 1
            fails.append(("WRONG-ANSWER (wrong entry)", lang, q, r["source_id"], r["score"], r["margin"]))
        else:
            fn += 1
            fails.append(("FALSE-REFUSAL", lang, q, r["abstain_reason"], r["score"], r["margin"]))

n_ans = sum(1 for *_, e in SET if e != "NONE")
print(f"[{name}] answerable {n_ans}: correct {correct} | false refusals {fn} | wrong entry {wrong_ans}")
print(f"[{name}] unanswerable {len(SET) - n_ans}: correctly refused {refused_ok} | wrongly answered {wrongly_answered}")
print(f"[{name}] TOTAL WRONG ANSWERS (target 0): {wrong_ans + wrongly_answered}")
for f in fails:
    print(" ", f)
