"""Builds the review workbooks for Habibat and Precious (plus consent forms and a tracker) into review/.
Run: python -m scripts.export_review   (needs the database loaded). Returned files are loaded back with scripts.import_review."""
import asyncio
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import select

from app.dependencies.database import SessionLocal, engine
from app.models import CorpusDoc
from app.pipeline.orchestrator import HANDOFF_TEXT
from app.services.voter_service import ABSTAIN_TEXT

OUT = Path("review")
(OUT / "templates").mkdir(parents=True, exist_ok=True)
LANGS = {"ha": "Hausa", "yo": "Yoruba", "ig": "Igbo", "pcm": "Nigerian Pidgin"}
VERDICT = ["Correct", "Fix", "Reject", "New"]
STATUS = ["Not started", "In progress", "Done", "Blocked"]


def write(path, sheets, dropdowns=None):
    dropdowns = dropdowns or {}
    with pd.ExcelWriter(path, engine="openpyxl") as w:
        for name, df in sheets.items():
            df.to_excel(w, sheet_name=name, index=False)
            ws = w.sheets[name]
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for i, col in enumerate(df.columns, 1):
                letter = get_column_letter(i)
                longest = max([len(str(col))] + [len(str(v)) for v in df[col].head(60)])
                ws.column_dimensions[letter].width = min(max(14, longest * 0.9), 60)
                for cell in ws[letter]:
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
                ws[f"{letter}1"].font = Font(bold=True)
                opts = dropdowns.get((name, col))
                if opts:
                    dv = DataValidation(type="list", formula1='"' + ",".join(opts) + '"', allow_blank=True)
                    ws.add_data_validation(dv)
                    dv.add(f"{letter}2:{letter}{max(ws.max_row, 2) + 300}")
    print("wrote", path)


def readme(lines):
    return pd.DataFrame({"Instructions (read first)": lines})


async def load_corpus():
    async with SessionLocal() as s:
        rows = (await s.execute(select(CorpusDoc).where(CorpusDoc.answer.is_not(None)))).scalars().all()
    await engine.dispose()
    d: dict = {}
    for r in rows:
        if "#" not in r.faq_id and not r.faq_id.startswith("OOS"):
            d.setdefault(r.faq_id, {})[r.language] = r
    return d


UI = {
    "ui_ask": "Ask a question", "ui_hold_to_talk": "Hold to talk", "ui_listening": "Listening...",
    "ui_find_unit": "Find my polling unit", "ui_report": "Report a problem", "ui_receipt": "Your receipt number",
    "ui_check_rumour": "Check a rumour", "ui_source": "Answer from an official INEC source",
    "ui_draft": "Draft translation: not yet reviewed by a native speaker",
    "ui_confirm_heard": "Did we hear you correctly?", "ui_play_audio": "Play audio answer",
}


def messages_df():
    msgs = {"abstain": ABSTAIN_TEXT, "handoff_claim": {"en": HANDOFF_TEXT["claim"]},
            "handoff_observe": {"en": HANDOFF_TEXT["observe"]}}
    msgs.update({k: {"en": v} for k, v in UI.items()})
    rows = []
    for key, texts in msgs.items():
        for lang in LANGS:
            rows.append(dict(key=key, language=lang, english=texts["en"] if "en" in texts else ABSTAIN_TEXT["en"],
                             current_text=texts.get(lang, ""), verdict="", corrected_or_new_text="", notes="",
                             reviewer_name="", date_reviewed=""))
    return pd.DataFrame(rows)


def blank_tests(langs_counts, writer=""):
    rows = []
    for lang, n in langs_counts:
        rows += [dict(writer=writer, language=lang, question="", expected_faq_id_or_REFUSE="", typo_or_very_short="", notes="")
                 for _ in range(n)]
    return pd.DataFrame(rows)


TEST_RULES = [
    "Write questions the way real voters ask them. Do NOT look at the app's existing questions first.",
    "Include some with typos, short fragments, and mixed languages (code-switching).",
    "About one third should be questions the app must REFUSE (who to vote for, rigging claims, unrelated topics, eligibility of special groups).",
    "Column D: choose the FAQ id that should answer it (see the 'FAQ list' tab), or REFUSE.",
]


def habibat(d):
    faq_list = pd.DataFrame([dict(faq_id=f, topic=d[f]["en"].topic, english_question=d[f]["en"].question) for f in sorted(d)])
    tr = []
    for lang in LANGS:
        for f in sorted(d):
            en, r = d[f]["en"], d[f].get(lang)
            tr.append(dict(faq_id=f, language=lang, topic=en.topic, english_question=en.question, english_answer=en.answer,
                           current_question=r.question if r else "", current_answer=r.answer if r else "",
                           status=r.review_status if r else "", verdict="", corrected_question="", corrected_answer="",
                           tone_or_other_notes="", reviewer_name="", date_reviewed=""))
    para = pd.DataFrame([dict(faq_id=f, language=lang, english_question=d[f]["en"].question, slot=s, your_paraphrase="")
                         for lang in ("ha", "yo") for f in sorted(d) for s in (1, 2, 3)])
    voice = pd.DataFrame([dict(sentence_id=f"{f}_{lang}", language=lang, text_to_read=d[f][lang].question, recorded="",
                               consent_noted="", file_name="", notes="") for lang in ("ha", "yo") for f in sorted(d) if lang in d[f]])
    signoff = pd.DataFrame([dict(language=n, reviewer_name="", role_or_background="", contact="", date="",
                                 rows_approved="", rows_rejected="", ok_to_be_credited_by_name="") for n in LANGS.values()])
    tests = blank_tests([("ha", 20), ("yo", 20)], writer="Habibat")
    guide = readme([
        "WHO: Habibat (Hausa and Yoruba lead). Igbo and Pidgin rows are for the reviewers you find.",
        "DUE: first drafts Wed 3 Dec | content freeze Sat 6 Dec | sign-offs Wed 10 Dec.",
        "Tab 1 Translations: the Hausa/Yoruba/Igbo/Pidgin text is a machine DRAFT and may be wrong. For each row choose Correct, Fix or Reject in the verdict column. If Fix, type the corrected text in the corrected columns.",
        "Yoruba: use correct tone marks. Hausa: use hooked letters. Keep INEC, PVC, BVAS and web addresses unchanged. Write so that an older, low-literacy listener understands it when read aloud.",
        "Tab 2 System messages: review or translate the app's labels and refusal messages (verdict New = you wrote it).",
        "Tab 3 Paraphrases: write 3 different ways a person might ask each question, in Hausa and in Yoruba.",
        "Tab 4 Test questions: write 20 per language. Do not look at the existing questions first. This becomes our honest test set.",
        "Tab 5 Voice script: after Tab 1 is corrected, record these sentences. Get consent from anyone else you record. Nobody under 18. Quiet room first, then normal background noise. Recordings stay private.",
        "Tab 7 Sign-off: one row per language you reviewed. Only reviewed text loses the draft label.",
        "Never invent rules, dates or procedures. If unsure, write a note instead of guessing.",
        "Do not rename tabs or column headers, so the sheet can be loaded back automatically.",
    ])
    write(OUT / "Habibat_review.xlsx", {
        "READ ME": guide, "1 Translations": pd.DataFrame(tr), "2 System messages": messages_df(), "3 Paraphrases": para,
        "4 Test questions": tests, "FAQ list": faq_list, "5 Voice script": voice, "7 Sign-off": signoff,
        "6 Test rules": readme(TEST_RULES),
    }, {("1 Translations", "verdict"): VERDICT, ("2 System messages", "verdict"): VERDICT,
        ("4 Test questions", "expected_faq_id_or_REFUSE"): sorted(d) + ["REFUSE"], ("5 Voice script", "recorded"): ["Yes", "No"]})


GAPS = [
    ("GAP-00", "Is there a 2027 version of INEC's voting procedure or voter guide? Compare it with the 2023 edition used so far.", "Decides whether current answers are still valid"),
    ("GAP-01", "Voting with a disability: assistance, assistive tools, ramps, priority", "Inclusion score; currently NO official text found"),
    ("GAP-02", "Priority for elderly, pregnant or nursing voters", "Common real question"),
    ("GAP-03", "What to bring on voting day", "Core voter question"),
    ("GAP-04", "Official voting hours for the 2027 election", "Time-sensitive; cite the election notice"),
    ("GAP-05", "What to do if your name is missing from the register at the polling unit", "High-stakes; cite carefully"),
    ("GAP-06", "How results are announced and who declares them", "Complements the IReV entry"),
    ("GAP-07", "Collecting a Permanent Voter's Card: where, who, what to bring", "Check current official guidance"),
    ("GAP-08", "Official channels to report a problem on election day", "Feeds the Observe module"),
]
DECISIONS = [
    ("DEC-01", "Refuse questions about eligibility of specific groups (foreigners, prisoners, people abroad) because the rules forbid tools from deciding eligibility. Or give us official text to answer with a citation.", "Refuse and point to INEC"),
    ("DEC-02", "Serve unreviewed translations with a visible 'draft translation' label until a native speaker signs off.", "Yes, labelled"),
    ("DEC-03", "Store only a one-way hash of each question, never the question text or any identity.", "Yes"),
    ("DEC-04", "Observer reports: anonymous by default, ward-level location only, deleted on request.", "Yes"),
    ("DEC-05", "Show a count on a public map only if at least 5 reports share the area (k = 5).", "Yes, k = 5"),
    ("DEC-06", "Data retention period for reports in any real pilot (propose a number of days).", "Propose"),
]
LICENCES = [
    ("BAAI/bge-m3", "Multilingual embeddings (core retrieval)", "TO VERIFY on the model card", ""),
    ("intfloat/multilingual-e5-small", "Embeddings (comparison only)", "TO VERIFY", ""),
    ("Axiveri/NaijaVox-2.0", "Speech-to-text candidate", "TO VERIFY (base is Whisper-large-v3)", ""),
    ("9jaLingo TTS-2 package and checkpoint", "Text-to-speech candidate", "TO VERIFY", ""),
    ("9jaLingo Spark-TTS African checkpoint", "Text-to-speech candidate", "Apache-2.0 per its model card; VERIFY", ""),
    ("SoroTTS", "Text-to-speech candidate", "TO VERIFY", ""),
    ("YarnGPT-local", "Text-to-speech candidate", "CC BY-NC-SA 4.0 per its model card = NON-COMMERCIAL. Do not ship.", ""),
    ("Organiser synthetic data pack", "All training and evaluation data", "See repo LICENSE and data licence; VERIFY", ""),
    ("INEC published documents", "Source text of FAQ answers", "Check reuse and attribution terms", ""),
    ("Fonts, icons, UI kit used by the frontend", "Frontend", "TO VERIFY", ""),
]
DOCS = [
    ("Safety and Limitations", "SAFETY_AND_LIMITATIONS.md", "Precious", "Wed 10 Dec"),
    ("Model / System Card", "MODEL_CARD.md", "Precious + Zeenatudeen (numbers)", "Wed 10 Dec"),
    ("Data Sheet (with provenance table)", "DATASHEET.md", "Precious", "Wed 10 Dec"),
    ("Evaluation Report", "EVALUATION_REPORT_TEMPLATE.md", "Zeenatudeen numbers, Precious wording", "Thu 11 Dec"),
    ("README: AI-assistance disclosure log", "README_TEMPLATE.md", "Precious + Zeenatudeen", "Thu 11 Dec"),
    ("Threat model review (STRIDE, LINDDUN) + incident playbook", "ARCHITECTURE.md (section)", "Precious reviews Zeenatudeen's draft", "Wed 10 Dec"),
    ("Privacy notice (Nigeria Data Protection Act 2023)", "new", "Precious", "Wed 10 Dec"),
    ("Consent forms: voice recording, usability test", "review/templates", "Precious finalises", "Wed 3 Dec"),
    ("Nonpartisan and funding policy statement", "new", "Precious", "Thu 11 Dec"),
]
TASKS = [
    ("Habibat", "Review Hausa and Yoruba translations (Tab 1)", "Wed 3 Dec"), ("Habibat", "Review and translate system messages (Tab 2)", "Wed 3 Dec"),
    ("Habibat", "Write 3 paraphrases per question per language (Tab 3)", "Fri 5 Dec"), ("Habibat", "Write 20 test questions each in Hausa and Yoruba (Tab 4)", "Fri 5 Dec"),
    ("Habibat", "Record voice clips with consent (Tab 5)", "Sat 6 Dec"), ("Habibat", "Listen to generated speech and mark acceptable/not", "Mon 8 Dec"),
    ("Habibat", "Find one Igbo and one Pidgin native reviewer", "Wed 3 Dec"), ("Habibat", "Return sign-off record", "Wed 10 Dec"),
    ("Precious", "Verify all English answers against sources (Tab 1)", "Wed 3 Dec"), ("Precious", "Close content gaps with cited answers (Tab 2)", "Fri 5 Dec"),
    ("Precious", "Decide the policy items (Tab 3)", "Wed 3 Dec"), ("Precious", "Write 25 English/Pidgin test questions (Tab 4)", "Fri 5 Dec"),
    ("Precious", "Complete the licence register (Tab 5)", "Fri 5 Dec"), ("Precious", "Draft required documents (Tab 6)", "Wed 10 Dec"),
    ("Precious", "Run 10 usability sessions with consent (Tab 7)", "Wed 10 Dec"), ("Precious", "Book mentors; confirm items with organisers (Tab 9)", "Wed 3 Dec"),
    ("Zeenatudeen", "Load reviewed content back into the system", "within 1 day of each return"), ("Zeenatudeen", "Score the third test set once, no tuning afterwards", "Mon 8 Dec"),
]
ORG_Q = [
    "What is the exact final submission time on 13 Dec? (The repo README says 22 Dec; the rules and onboarding say 13 Dec.)",
    "Confirm the demo video limit (3 minutes per the general rules).",
    "When are the IP terms and participant agreement published?",
    "Which mentors cover data protection and accessibility, and how do we book them?",
    "May teams use text copied from public INEC documents as the approved FAQ corpus (with citations)?",
    "Is a third-party text-to-speech or speech model allowed, if it runs on our own server and uses no real voter data?",
]


def precious(d):
    src = pd.DataFrame([dict(faq_id=f, topic=d[f]["en"].topic, english_question=d[f]["en"].question,
                             english_answer=d[f]["en"].answer, current_source=d[f]["en"].source, verdict="", corrected_answer="",
                             official_source_title="", official_source_link="", edition_or_year="", date_accessed="", notes="", reviewer_name="")
                        for f in sorted(d)])
    gaps = pd.DataFrame([dict(gap_id=g, what_to_find=w, why_it_matters=y, status="", proposed_question="", proposed_answer="",
                              official_source_title="", official_source_link="", edition_or_year="", date_accessed="", notes="")
                         for g, w, y in GAPS])
    dec = pd.DataFrame([dict(decision_id=i, question=q, our_recommendation=r, decision="", rationale="", decided_by="", date="")
                        for i, q, r in DECISIONS])
    lic = pd.DataFrame([dict(item=i, used_for=u, licence_noted=l, licence_checked_and_link=c, commercial_use_ok="", attribution_required="",
                             checked_by="", date_checked="") for i, u, l, c in LICENCES])
    docs = pd.DataFrame([dict(document=a, template_or_file=b, owner=c, due=e, status="", notes="") for a, b, c, e in DOCS])
    usab = pd.DataFrame([dict(participant_id=f"P{i:02d}", group="", consent_signed="", date="", task1_find_polling_unit="",
                              task2_ask_in_own_language="", task3_file_a_report="", satisfaction_1_to_5="", notes="") for i in range(1, 11)])
    tasks = pd.DataFrame([dict(owner=o, task=t, due=du, status="") for o, t, du in TASKS if o in ("Precious", "Zeenatudeen")])
    org = pd.DataFrame([dict(question=q, answer="", asked_on="", answered_by="") for q in ORG_Q])
    tests = blank_tests([("en", 15), ("pcm", 10)], writer="Precious")
    guide = readme([
        "WHO: Precious (sources, policy, documents, usability).",
        "DUE: Tabs 1, 3, 9 by Wed 3 Dec | Tabs 2, 4, 5 by Fri 5 Dec | documents and usability by Wed 10 Dec.",
        "Tab 1 Source check: open each source, confirm every claim is stated there. Verdict Verified, Corrected (type the exact corrected wording) or Remove. Record the link and date accessed.",
        "Important: the current sources are the 2023 INEC procedure and the INEC voter registration portal. Check GAP-00 on Tab 2 first: is there a 2027 version?",
        "Tab 2 Content gaps: find official public text for each topic and write a short answer with the citation. If there is no official text, set status to 'No official source' and leave the answer empty. Never fill gaps from memory.",
        "Tab 3 Policy decisions: approve or change each recommendation and give your reason.",
        "Tab 4 Test questions: write them without looking at the app's questions; label each with the FAQ id or REFUSE.",
        "Tab 5 Licence register: open each model or dataset page and record the licence. Flag anything non-commercial.",
        "Tab 6 Documents: use the official templates in the 'official_templates' folder; Zeenatudeen supplies the numbers.",
        "Tab 7 Usability: 10 consenting participants, at least 2 with a disability and 2 older adults. Use the consent form in templates/.",
        "Tab 9 Organiser questions: ask them and record the answers.",
        "No real personal data anywhere (no voter ID numbers, phone numbers or names of voters).",
        "Do not rename tabs or column headers, so the sheet can be loaded back automatically.",
    ])
    write(OUT / "Precious_review.xlsx", {
        "READ ME": guide, "1 Source check": src, "2 Content gaps": gaps, "3 Policy decisions": dec, "4 Test questions": tests,
        "5 Licence register": lic, "6 Documents": docs, "7 Usability": usab, "8 Tasks": tasks, "9 Organiser questions": org,
        "FAQ list": pd.DataFrame([dict(faq_id=f, topic=d[f]["en"].topic, english_question=d[f]["en"].question) for f in sorted(d)]),
    }, {("1 Source check", "verdict"): ["Verified", "Corrected", "Remove"],
        ("2 Content gaps", "status"): ["Not started", "Found source", "No official source", "Drafted"],
        ("3 Policy decisions", "decision"): ["Approve", "Change", "Need advice"],
        ("4 Test questions", "expected_faq_id_or_REFUSE"): sorted(d) + ["REFUSE"],
        ("5 Licence register", "commercial_use_ok"): ["Yes", "No", "Unclear"],
        ("6 Documents", "status"): STATUS, ("7 Usability", "consent_signed"): ["Yes", "No"],
        ("7 Usability", "group"): ["Disability", "Older adult", "Other"], ("8 Tasks", "status"): STATUS})


VOICE_CONSENT = """# Voice recording consent (CivicSphere NG test)
I agree to be recorded reading short sentences for testing a speech tool. I understand:
- This is a hackathon prototype using only practice data. No real voter information is collected.
- My recordings are used only to measure how well the tool understands speech and are not published.
- Recordings are kept privately by the team and deleted after the competition unless I agree otherwise in writing.
- I can stop or withdraw at any time and ask for my recording to be deleted.
- I am 18 or older.

Name: ____________  Language: ____________  Date: ____________  Signature: ____________
"""
USABILITY_CONSENT = """# Usability test consent (CivicSphere NG)
I agree to try a prototype voter-information app and answer a few questions. I understand:
- This is a hackathon prototype, not an official INEC service. It uses practice data only.
- I will not enter any real personal information such as a voter card number.
- Notes about how easily I completed tasks may be reported without my name.
- I can stop at any time without giving a reason.
- I am 18 or older.

Participant ID: ______  Date: ____________  Signature: ____________
"""
HOW_TO = """# How to use these files
1. Open the .xlsx in Google Sheets (File > Import) or Excel.
2. Read the READ ME tab first, then work through the numbered tabs.
3. Do not rename tabs or column headers.
4. Send the finished file back to Zeenatudeen as a download (.xlsx), and tell him which tabs are done.
5. If you are unsure, write a note. Do not guess.
"""


async def main():
    d = await load_corpus()
    habibat(d)
    precious(d)
    zt = pd.DataFrame([dict(owner=o, task=t, due=du, status="") for o, t, du in TASKS])
    write(OUT / "Team_tracker.xlsx", {"All tasks": zt}, {("All tasks", "status"): STATUS})
    (OUT / "templates" / "voice_consent.md").write_text(VOICE_CONSENT, encoding="utf-8")
    (OUT / "templates" / "usability_consent.md").write_text(USABILITY_CONSENT, encoding="utf-8")
    (OUT / "HOW_TO_USE.md").write_text(HOW_TO, encoding="utf-8")
    print(f"\nFAQ entries exported: {len(d)}")


asyncio.run(main())
