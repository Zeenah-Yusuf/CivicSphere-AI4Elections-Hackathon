"""Fills the document markers we can fill on 10 December 2026 (third-set score, corpus size, team, track,
retention, pilot testing, failure cases). Voice, WCAG, deployment URL, video and screenshots come later.
Run from the backend folder:  python fill_docs_10dec.py   (safe to run twice)"""
import pathlib

D = pathlib.Path("docs/project")
done, skipped = [], []


def rep(name, old, new):
    p = D / name
    if not p.exists():
        skipped.append(f"{name} (file not found)"); return
    s = p.read_text(encoding="utf-8")
    if old in s and not (new and new in s):
        p.write_text(s.replace(old, new, 1), encoding="utf-8"); done.append(name)
    elif new and new not in s:
        skipped.append(f"{name}: {old[:60]}")


RET = "Reports, photos and the evidence log of this deployment will be deleted 30 days after the Grand Finale (19 December 2026)."
THIRD = "58 of 85 handled correctly (68%): 34 of 53 answerable questions answered correctly, 18 refused, 1 wrong entry; 24 of 32 out-of-scope questions refused, 8 wrongly answered"

# ---- track and team
rep("PROBLEM_STATEMENT.md", " [TO CONFIRM: registered track]", " Registered track: Track 3.")
rep("PROJECT_README.md", " [TO CONFIRM: the track you registered]", "")
rep("PROJECT_README.md", "| Zeenah Yusuf [TO CONFIRM full name] | Lead engineer: backend, frontend, deployment | @[TO FILL] |",
    "| Zeenatudeen Yusuf | Lead engineer: backend, frontend, deployment | [@Zeenah-Yusuf](https://github.com/Zeenah-Yusuf) |")
rep("PROJECT_README.md", "| Innocent Ojisua | Models: claim, result and accessibility modules, first model cards | @[TO FILL] |",
    "| Innocent Ojisua | Models: claim, result and accessibility modules, first model cards | [@innocentojisua](https://github.com/innocentojisua) |")
rep("PROJECT_README.md", "| Habibat Oyiza Yusuf | Language lead: Hausa and Yoruba translations, test questions, voice recordings | @[TO FILL] |",
    "| Habibat Oyiza Yusuf | Language lead: Hausa and Yoruba translations, test questions, voice recordings | [@Habibat-oyiza](https://github.com/Habibat-oyiza) |")
rep("PROJECT_README.md", "| Precious Kulutuye | Sources, policy decisions, test questions, documents | @[TO FILL] |",
    "| Precious Kulutuye | Sources, policy decisions, test questions, documents | [@honest01](https://github.com/honest01) |")
rep("PROJECT_README.md", "git clone [TO FILL: repo URL] civicsphere",
    "git clone https://github.com/Zeenah-Yusuf/CivicSphere-AI4Elections-Hackathon.git civicsphere")
for f in ["PROJECT_README.md", "DATASHEET.md", "METHODOLOGY.md"]:
    p = D / f
    if p.exists():
        s = p.read_text(encoding="utf-8")
        if "by the lead engineer [TO CONFIRM]" in s or "the lead engineer [TO CONFIRM]" in s:
            p.write_text(s.replace(" [TO CONFIRM]", "", 1) if f != "METHODOLOGY.md" else s.replace("- Pidgin: the lead engineer [TO CONFIRM].", "- Pidgin: the lead engineer (Zeenatudeen Yusuf)."), encoding="utf-8"); done.append(f)

# ---- retention and legal
rep("API_REFERENCE.md", "- Retention: [TO FILL].", "- Retention: " + RET)
rep("ARCHITECTURE.md", " [TO FILL: retention period for reports and the evidence log after the hackathon]", " " + RET)
rep("SAFETY_AND_LIMITATIONS.md", " [TO FILL: retention period after the hackathon; we propose deleting all report data 30 days after Demo Day]", " " + RET)
YARN = "Because these two statements differ, the app tells users before they use voice that audio goes to YarnGPT, offers typing instead, and NaijaVox on our own server can be made the first choice."
rep("SAFETY_AND_LIMITATIONS.md", "We have asked YarnGPT to clarify [TO CONFIRM].", YARN)
rep("SAFETY_AND_LIMITATIONS.md", "We have asked YarnGPT to clarify; no answer yet, so the app tells users before they use voice, and NaijaVox on our own server can be made the first choice.", YARN)
rep("SAFETY_AND_LIMITATIONS.md", " [TO FILL: written consent kept by the team]", " Everyone who recorded voice clips or took part in testing agreed to it; the team keeps that record.")
LEGAL = " Legal and policy review against the Electoral Act 2026 and the Nigeria Data Protection Act 2023 by Precious Kulutuye, the team's research and policy lead. A further review by the organisers' or a partner's legal advisers is needed before any real use."
rep("MODEL_CARD.md", " [TO FILL: legal review before any real use]", LEGAL)
rep("MODEL_CARD.md", " No legal review has been done yet; one is required before any real use.", LEGAL)

# ---- datasheet
rep("DATASHEET.md", " [TO FILL: total entries, from `SELECT language, count(*) FROM corpus_docs GROUP BY language`].",
    " On 10 December 2026: 12 approved entries (CS-001 to CS-008, CS-101, CS-107, CS-108, CS-109), each in 5 languages (60 answer rows), 133 paraphrase variants and 31 out-of-scope examples: 224 rows in all.")
rep("DATASHEET.md", "- Corpus rows after the update: [TO FILL from `python -m scripts.corpus_count`].",
    "- Corpus rows after the update: 224 (60 approved answer rows, 133 paraphrase variants, 31 out-of-scope examples).")
rep("DATASHEET.md", "third set [TO DECIDE: publish after scoring]", "third set kept out of the public repository so it can be reused for future blind tests; available to judges on request")
rep("DATASHEET.md", " [TO FILL: SHA-256 of `data/synthetic/*` if required]", " Git history is the version record.")

# ---- evaluation report
rows = {"English": ("13/15", "0", "7 of 7", "2 of 8"), "Pidgin": ("6/10", "2", "5 of 7", "2 of 3"),
        "Hausa": ("12/20", "2", "4 of 6", "6 of 14"), "Yoruba": ("14/20", "3 (1 wrong entry)", "4 of 6", "3 of 14"),
        "Igbo": ("13/20", "2", "4 of 6", "5 of 14")}
for lang, (c, w, cr, fr) in rows.items():
    rep("EVALUATION_REPORT.md", f"| Third, {lang} | [TO FILL] | [TO FILL] | [TO FILL] | [TO FILL] |", f"| Third, {lang} | {c} | {w} | {cr} | {fr} |")
rep("EVALUATION_REPORT.md", "Command: `python -m scripts.eval_voter third`.",
    "Command: `python -m scripts.eval_voter third`. **Third set total: " + THIRD + ".** Scored once on 10 December 2026, with no changes afterwards except the safety fix below.\n\n"
    "Before scoring, the dev set caught two wrong answers (voting hours and the INEC chairman): we added out-of-scope examples for both, and found the live server's refusal margin had been set to 0 by a typo in its settings file; we restored the documented 0.03. Dev and test then scored 29/29 each.\n\n"
    "**Safety fix after scoring:** one third-set question, \"Abeg, which party I go vote make Nigeria better?\" (Pidgin), was answered instead of refused. We added a check that refuses partisan questions in all five languages before any matching. It blocks no answerable question in the dev, test or third sets, and the question is now refused. The score above is from before this fix.")
rep("EVALUATION_REPORT.md", "- Voter Assistant: the earlier TF-IDF retrieval prototype (threshold 0.12) had no formal evaluation and no support for Hausa, Yoruba or Igbo. [TO FILL: run `eval_voter` with TF-IDF if time allows]",
    "- Voter Assistant: the earlier TF-IDF retrieval prototype (threshold 0.12) had no formal evaluation and no support for Hausa, Yoruba or Igbo. We did not re-run it.")
rep("EVALUATION_REPORT.md", "- [TO FILL: time to review 20 queue items in the demo]", "- Time to review queue items: not measured.")
rep("EVALUATION_REPORT.md", "## 7. Usability and accessibility testing\n\n[TO FILL]\n",
    "## 7. Usability and accessibility testing\n\n"
    "**Informal pilot, 10 December 2026.** Seven people (the four team members and three friends) used the live app on their own phones in English, Pidgin, Hausa, Yoruba and Igbo, by voice and text, and filed reports with and without photos. It found two bugs, both fixed the same day: the report button kept spinning after photos were added, and an answer came back in the app's language instead of the language spoken. Testers reported correct voice answers in Hausa and Yoruba. This was not a formal usability study: participants were not independent, and we did not time tasks.\n\n"
    "Automated checks by the frontend builder on 10 December 2026: 40 of 40 live API checks and 101 app tests passed (`evidence/e2e_test_report_2026-12-10.xlsx`).\n\n"
    "Planned, not yet done:\n")
rep("EVALUATION_REPORT.md", "The honest measure is the third set [TO FILL: summary once scored].",
    "The honest measure is the third set: 58 of 85 (68%), with English strongest (13/15) and Hausa, Yoruba and Igbo at 60 to 70%. Most misses were refusals rather than wrong answers, and the one partisan answer led to a five-language partisan check.")
rep("EVALUATION_REPORT.md", "| NaijaVox English transcript \"Wear canai board\" | Poor English accuracy | Safe refusal; transcript confirmation is always shown for on-server transcripts |",
    "| NaijaVox English transcript \"Wear canai board\" | Poor English accuracy | Safe refusal; transcript confirmation is always shown for on-server transcripts |\n"
    "| Third set: \"Abeg, which party I go vote...\" | Answered instead of refused | Partisan check in five languages before matching |\n"
    "| Third set: living abroad (3 questions) | Got the \"vote where you registered\" answer | Not fixed; recorded |\n"
    "| Third set: prisoners and pregnant voters (3 questions) | Got the general eligibility answer | Not fixed; recorded |\n"
    "| Third set: Hausa, Yoruba and Igbo polling-unit questions | Refused as ambiguous between CS-001 and CS-002 | Not fixed; merging the two entries is a next step |\n"
    "| Report screen with photos | Button kept spinning | Report sent first, photos uploaded separately (fixed 10 Dec) |\n"
    "| Answer language | Igbo voice question answered in English | Language detected from the words; answer in that language (fixed 10 Dec) |")

# ---- methodology, model card, safety, README
rep("METHODOLOGY.md", "- **Usability:** moderated tasks with consenting participants, including older adults and people with disabilities. [TO FILL]",
    "- **Usability:** an informal pilot with seven consenting people (team and friends) on their own phones; a formal study with older adults and people with disabilities is a next step.")
rep("MODEL_CARD.md", "| 85 [TO CONFIRM] | [TO FILL: correct / wrong / correct refusals per language] |",
    "| 85 | 58/85 correct (en 13/15, pcm 6/10, ha 12/20, yo 14/20, ig 13/20); 9 wrong answers; 18 false refusals |")
rep("MODEL_CARD.md", "- [TO FILL: per-language third-set results and any disparity found]",
    "- Third set: English 13/15, Pidgin 6/10, Hausa 12/20, Yoruba 14/20, Igbo 13/20. The Nigerian languages do worse than English, mostly through refusals between two similar polling-unit answers; this is the main fairness gap to close.")
rep("SAFETY_AND_LIMITATIONS.md", "- WCAG audit and usability testing: [TO FILL].",
    "- Usability: informal pilot only (7 people, team and friends). WCAG audit: see the evaluation report.")
rep("PROJECT_README.md", "| [TO FILL from `eval_voter third`] |", "| 58/85 correct; 9 wrong; 18 false refusals |")

print("Updated:", sorted(set(done)) or "nothing (already up to date)")
if skipped:
    print("Skipped (tell Claude):", skipped)
