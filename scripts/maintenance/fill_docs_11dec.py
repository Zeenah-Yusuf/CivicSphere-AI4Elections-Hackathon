"""Records the 11 December 2026 corpus changes (CS-109 phrasings, postponement decoys) in the docs.
Run from the backend folder:  python scripts/maintenance/fill_docs_11dec.py   (safe to run twice)"""
import pathlib
import re

D = pathlib.Path("docs/project")
done, notes = [], []

NOTE = (
    "\n\n**Changes after scoring (11 December 2026, for the demo):** \"when presidential election\" and "
    "\"presidential election date\" were refused (similarity 0.69, just under the 0.70 threshold). We added 9 short "
    "phrasings of the election-dates entry (CS-109) in all five languages. The test set then caught one new wrong "
    "answer (\"Will the election hold on the scheduled date?\" got the dates, although nobody can promise the date "
    "will not move), so we added 6 out-of-scope examples about postponement. Dev and test are back to 29/29 each "
    "with 0 wrong answers. None of the new phrasings copies a test question (checked automatically against all 85 "
    "third-set questions). The third-set score above was not re-run and stays as recorded. The corpus is now 239 rows."
)

# ---- evaluation report: note after the safety-fix paragraph
p = D / "EVALUATION_REPORT.md"
s = p.read_text(encoding="utf-8")
anchor = "The score above is from before this fix."
if "Changes after scoring (11 December 2026" not in s:
    if anchor in s:
        s = s.replace(anchor, anchor + NOTE, 1)
        p.write_text(s, encoding="utf-8"); done.append("EVALUATION_REPORT.md (note after the safety fix)")
    else:
        notes.append("EVALUATION_REPORT.md: safety-fix paragraph not found; add the note by hand")

# ---- corpus size: 224 -> 239 wherever it is stated as a row count
for f in sorted(D.glob("*.md")) + [pathlib.Path("README.md")]:
    if not f.exists():
        continue
    t = f.read_text(encoding="utf-8")
    new = re.sub(r"\b224(\s+(?:rows|corpus rows|entries))", r"239\1", t)
    new = re.sub(r"\b133 variants\b", "142 variants", new)
    new = re.sub(r"\b31 decoys\b", "37 decoys", new)
    new = re.sub(r"\b31 out-of-scope\b", "37 out-of-scope", new)
    if new != t:
        f.write_text(new, encoding="utf-8"); done.append(f"{f} (corpus size)")
    for line in new.splitlines():
        if re.search(r"\b224\b|\b133\b|\b31 (decoy|out)", line):
            notes.append(f"{f}: check this line by hand: {line.strip()[:120]}")

print("Changed:", ", ".join(done) or "nothing")
for n in notes:
    print("-", n)
