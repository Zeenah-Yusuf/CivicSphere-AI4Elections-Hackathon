"""Documents "Look up the law" (2 January 2027) and moves the retention date to the new Grand Finale date.
Run from the project root:  python scripts/maintenance/fill_docs_law_2jan.py   (safe to run twice)"""
import pathlib

done = []


def edit(path, fn, label):
    p = pathlib.Path(path)
    if not p.exists():
        print(f"- {path}: not found, skipped"); return
    old = p.read_text(encoding="utf-8"); new = fn(old)
    if new != old:
        p.write_text(new, encoding="utf-8"); done.append(f"{path} ({label})")


OLD_DATE = "30 days after the Grand Finale (19 December 2026)"
NEW_DATE = "30 days after the Grand Finale (27 January 2027)"
for f in ["docs/project/SAFETY_AND_LIMITATIONS.md", "docs/project/ARCHITECTURE.md", "docs/project/API_REFERENCE.md"]:
    edit(f, lambda t: t.replace(OLD_DATE, NEW_DATE), "retention date")

LAW_SAFETY = """### Look up the law (added 2 January 2027)

- The page shows sections of the Electoral Act 2026 word for word, with the section number, its Part and a link to the PDF page. No AI writes, summarises or rewords anything on it.
- Each result is labelled "Official text, not an approved answer". Plain answers in the five languages stay on the Ask screen.
- Below a score cut-off (`LAW_MIN_SCORE`) nothing is shown, and the person is pointed to the full Act instead of a weak match.
- Partisan questions are refused here as on Ask. Questions are stored only as keyed hashes in the evidence log.
- The Act is published in English, so its text is shown in English; the page's labels are translated by the native-speaker reviewers. INEC's Regulations and Guidelines 2026 are not included yet: our copy is a scan, and text recognised from a scan could misquote the law until it is proofread.

## 4. Known limitations"""
edit("docs/project/SAFETY_AND_LIMITATIONS.md",
     lambda t: t if "### Look up the law" in t else t.replace("## 4. Known limitations", LAW_SAFETY, 1), "law section")

ROW = ("| Look up the law | 3 | Search the Electoral Act 2026 and read the matching sections word for word, with section "
       "number and PDF page; nothing AI-written; nothing shown below a score cut-off | Cut-off set with "
       "`scripts/check_law.py` on sample questions |")
edit("README.md", lambda t: t if "| Look up the law |" in t else t.replace("| Voice | 3 |", ROW + "\n| Voice | 3 |", 1),
     "modules row")
print("Changed:", ", ".join(done) or "nothing")
