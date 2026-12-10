"""Fixes inconsistencies in docs/project/EVALUATION_REPORT.md found on 10 December 2026.
Run from the backend folder:  python fix_eval_report.py   (safe to run twice)"""
import pathlib

p = pathlib.Path("docs/project/EVALUATION_REPORT.md")
s = p.read_text(encoding="utf-8")
done, missing = [], []


def rep(old, new, label):
    global s
    if old in s:
        s = s.replace(old, new, 1); done.append(label)
    elif new not in s:
        missing.append(label)


# 1. dev and test sets now have 29 questions each (eval_voter output, 10 Dec)
rep("| Voter dev | Team | 18 (en, pcm) | Used to choose thresholds |",
    "| Voter dev | Team | 29 | Used to choose thresholds |", "section 2 dev size")
rep("| Voter test | Team | 17 (en, pcm) | Used in the sweep, so not fully held out |",
    "| Voter test | Team | 29 | Used in the sweep, so not fully held out |", "section 2 test size")
rep("| Dev | 18/18 | 0 | included | 0 |", "| Dev | 29/29 | 0 | included | 0 |", "results dev row")
rep("| Test | 17/17 | 0 | included | 0 |", "| Test | 29/29 | 0 | included | 0 |", "results test row")

# 2. the first voice paragraph is the earlier 8-clip check; say so
rep("End-to-end through the live API after padding: **8 of 8 clips",
    "First check, before the 40-clip run: end-to-end through the live API after padding, **8 of 8 clips",
    "voice first check label")

# 3. section 7: the audit is done; the formal study is still planned
rep("Planned, not yet done:\n- Participants:",
    "Formal usability study, planned and not yet done:\n- Participants:", "section 7 heading")
rep("- Measures: task success, time, errors, comments.\n- WCAG 2.2 AA audit: tool used, issues found, fixes.\n",
    "- Measures: task success, time, errors, comments.\n", "section 7 done WCAG line")

# 4. conclusion: "zero wrong answers on our sets" is not true for the third set
rep("Retrieval with abstention gave zero wrong answers on our sets, and voice now works in all five languages within about 3 seconds.",
    "Retrieval with abstention gave zero wrong answers on the dev and test sets and in the 40-clip voice run, "
    "and voice works in all five languages in under 3 seconds. Against our targets: voice end-to-end, voice "
    "speed, Pidgin word error rate and severe-report recall were met; zero wrong answers and 90% per language "
    "were not met on the third set (9 wrong answers, 68% overall).",
    "conclusion")

p.write_text(s, encoding="utf-8")
print("Changed:", ", ".join(done) or "nothing")
for m in missing:
    print("- not found (check by hand):", m)
