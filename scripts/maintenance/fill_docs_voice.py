"""Fills the voice and Claim Desk results measured on 10 December 2026. Safe to run twice.
Run from the backend folder:  python fill_docs_voice.py"""
import pathlib

D = pathlib.Path("docs/project")
done, skipped = [], []


def rep(name, old, new):
    p = D / name
    if not p.exists():
        skipped.append(f"{name} (file not found)"); return
    s = p.read_text(encoding="utf-8")
    if old in s and new not in s:
        p.write_text(s.replace(old, new, 1), encoding="utf-8"); done.append(name)
    elif new not in s:
        skipped.append(f"{name}: {old[:60]}")


rep("EVALUATION_REPORT.md", "Word error rate on all 40 clips: [TO FILL from `python -m scripts.spike_yarn 40`].",
    "**40-clip run, 10 December 2026** (8 questions × 5 languages, through the live speech pipeline; outputs in `evidence/voice_results.txt` and `evidence/voice_e2e.txt`): word error rate **18.4%** overall, or **12.9%** without three clips whose reference text is shorter than what was spoken (CS-001 and CS-004 in Igbo, CS-004 in Yoruba). Median 2.3 s per clip, slowest 2.6 s; all 40 handled by YarnGPT. End to end, **37 of 40** spoken questions got the right answer, **3 were refused, 0 were wrong**.")
for lang, w, e in [("English", "10.0%", "8"), ("Pidgin", "9.0%", "8"), ("Hausa", "30.0%", "7 (1 refusal)"),
                   ("Yoruba", "12.5% (3.5% with full references)", "7 (1 refusal)"), ("Igbo", "31.6% (14.5% with full references)", "7 (1 refusal)")]:
    rep("EVALUATION_REPORT.md", f"| {lang} | [TO FILL] | [TO FILL]/8 |", f"| {lang} | {w} | {e}/8 |".replace(" (1 refusal)/8", "/8 (1 refusal)"))
rep("EVALUATION_REPORT.md", "| Third set: \"Abeg, which party I go vote...\" | Answered instead of refused | Partisan check in five languages before matching |",
    "| Third set: \"Abeg, which party I go vote...\" | Answered instead of refused | Partisan check in five languages before matching |\n"
    "| Voice: \"BVAS\" heard as \"bevers\", \"bibas\", \"bevas\", \"belverse\" | Two of the three voice refusals (Hausa, Yoruba) | Not fixed; these spellings can be added to the term correction |\n"
    "| Voice: Hausa words joined or split, hooked letters dropped | Highest word error rate (30%) | Transcript confirmation for Hausa, Yoruba and Igbo |")
rep("MODEL_CARD.md", "| Voice transcription | 40 | [TO FILL: word error rate per language] | Time per clip 1.3 to 3.0 s on 17 clips |",
    "| Voice transcription | 40 | Word error rate 18.4% (en 10.0%, pcm 9.0%, ha 30.0%, yo 12.5%, ig 31.6%); spoken question to correct answer 37/40, 3 refusals, 0 wrong | Median 2.3 s per clip; Hausa and Igbo have the most errors |")
rep("MODEL_CARD.md", "| Claim Desk, unseen templates | [TO FILL: n] |", "| Claim Desk, unseen templates | 91 test claims (300 claims, 21 templates, split by template) |")
rep("PROJECT_README.md", "| Voice (YarnGPT) | End-to-end correct answer | 8/8 | Recorded clips, all 5 languages |",
    "| Voice (YarnGPT) | End-to-end correct answer | 37/40, 3 refusals, 0 wrong | 40 recorded clips, all 5 languages |")
rep("PROJECT_README.md", "Word error rate: [TO FILL from 40-clip run] |", "Word error rate 18.4% on 40 clips (median 2.3 s) |")
csv = pathlib.Path("data/synthetic/incident_reports_synthetic.csv")
if csv.exists():
    n = sum(1 for _ in csv.open(encoding="utf-8")) - 1
    rep("EVALUATION_REPORT.md", "| Incident reports | Organiser pack | [TO FILL] | Held-out split |", f"| Incident reports | Organiser pack | {n} | 5-fold cross-validation |")
    rep("MODEL_CARD.md", "| Report triage | [TO FILL: n] |", f"| Report triage | {n} reports, 5-fold cross-validation |")
else:
    skipped.append("data/synthetic/incident_reports_synthetic.csv not found (triage sample size)")
print("Updated:", sorted(set(done)) or "nothing (already up to date)")
if skipped:
    print("Skipped (tell Claude):", skipped)
