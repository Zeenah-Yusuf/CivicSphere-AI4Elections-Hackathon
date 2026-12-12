"""Records the 12 December 2026 fixes (re-run: 62/85, set no longer held out) in the docs.
Run from the backend folder:  python scripts/maintenance/fill_docs_12dec.py   (safe to run twice)"""
import pathlib
import re

D = pathlib.Path("docs/project")
done, notes = [], []

NOTE = (
    "\n\n**Fixes after scoring (12 December 2026):** a diagnosis of the remaining misses showed the right answer "
    "losing narrowly to a neighbouring entry (disability to CS-003, first-time voting to CS-002 or CS-003, checking "
    "a polling unit to CS-008), and out-of-scope questions (voting from abroad, prisoners, pregnancy, going to court) "
    "getting a general answer. We added 16 English and Pidgin phrasings to CS-001, CS-003, CS-005, CS-006 and CS-101 "
    "and 10 English and Pidgin out-of-scope examples; none copies a test question (checked automatically). Dev and "
    "test stayed at 29/29 each with 0 wrong answers. Re-running the third set after all fixes gives **62 of 85 (73%): "
    "37 of 53 answerable questions correct, 15 refused, 1 wrong entry; 25 of 32 out-of-scope questions refused, 7 "
    "wrongly answered (8 wrong in total).** Because these fixes were aimed at the error groups the third set revealed, "
    "the set is no longer held out, and 58 of 85 remains the independent score. The English and Pidgin phrasings "
    "barely moved the Hausa, Yoruba and Igbo questions (the abroad and prisoner questions kept almost the same "
    "scores), which shows that closing the gap needs phrasings written by native speakers. The corpus is now 265 rows."
)

p = D / "EVALUATION_REPORT.md"
s = p.read_text(encoding="utf-8")
if "Fixes after scoring (12 December 2026)" not in s:
    anchor = "The corpus is now 239 rows."
    if anchor in s:
        s = s.replace(anchor, anchor + NOTE, 1)
        p.write_text(s, encoding="utf-8"); done.append("EVALUATION_REPORT.md (12 December note)")
    else:
        notes.append("EVALUATION_REPORT.md: the 11 December note was not found; add the 12 December note by hand")

f = D / "DATASHEET.md"
t = f.read_text(encoding="utf-8")
new = t.replace("Corpus rows after the update: 239 (60 approved answer rows, 142 paraphrase variants, 37 out-of-scope examples).",
                "Corpus rows after the update: 265 (60 approved answer rows, 158 paraphrase variants, 47 out-of-scope examples).")
if new != t:
    f.write_text(new, encoding="utf-8"); done.append("DATASHEET.md (corpus counts)")
elif "265 (60 approved" not in t:
    notes.append("DATASHEET.md: corpus line not found; set it to 265 rows (60 approved, 158 variants, 47 out-of-scope)")

r = pathlib.Path("README.md")
t = r.read_text(encoding="utf-8")
old = "Independent third set: **58/85 (68%)**, 9 wrong, most misses were refusals"
if old in t and "62/85 after targeted fixes" not in t:
    r.write_text(t.replace(old, "Independent third set: **58/85 (68%)**, 9 wrong, most misses were refusals; "
                                 "62/85 after targeted fixes (set no longer held out)"), encoding="utf-8")
    done.append("README.md (modules table)")
elif "62/85 after targeted fixes" not in t:
    notes.append("README.md: third-set line not found; add '62/85 after targeted fixes (set no longer held out)' by hand")

print("Changed:", ", ".join(done) or "nothing")
for n in notes:
    print("-", n)
